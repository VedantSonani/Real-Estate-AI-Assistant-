import json
from typing import Optional, Annotated
from langchain.tools import tool, ToolRuntime
from langgraph.prebuilt import InjectedState
from langgraph.types import Command, interrupt
from langchain_core.messages import ToolMessage
from pydantic import BaseModel

from App.app import App
from Graph.state import State
# Ahmedabad, Surat, Mumbai, Pune, Delhi, Bengaluru, Hyderabad, Chennai

class Listing(BaseModel):
    bhk: Optional[int]
    city: Optional[str]
    max_price_inr: Optional[int]

class Tools:
    @tool
    def search_knowledge_base(query: str, runtime: ToolRuntime) -> str:
        """
        Retrieves relevant information from the knowledge base based on the user's query.

        Use this tool for any query that is NOT about active property listings — such as
        questions about Shah Griha Realty's services, the property buying or selling 
        process, documentation requirements, stamp duty, RERA compliance, home loan 
        eligibility, or neighbourhood profiles.

        Do NOT use this tool for queries about specific listings, pricing, availability,
        or property configurations — use get_listing_info for those instead.

        Args:
            query (str): The user's question or topic for which information is sought.

        Returns:
            str: A formatted string containing the most relevant excerpts from the
                    knowledge base. Returns a not-found message if no relevant content
                    is available.
        """
        print("Invoking search_knowledge_base with query:", query)
        # retrieve relevant chunks from vector store based on query
        state = runtime.state
        relevant_chunks = App.vector_store.similarity_search_with_score(query, k=3)
            
        try:
            output_str = "\n\n".join(doc.page_content for doc, score in relevant_chunks)
        except Exception as e:
            print("Error processing search results:", str(e))
            output_str = ""
        
        state["context"] = relevant_chunks
        state["messages"] = [ToolMessage(content=output_str, tool_call_id=runtime.tool_call_id)]
        
        return Command(update = state)
        

    @tool
    def get_listing_info(Listing: Listing) -> list:
        """
        Retrieves active property listings from Shah Griha Realty's database,
        filtered by any combination of BHK configuration, city, and maximum budget.
        At least one filter must be provided.

        Use this tool when the user asks about available properties or provides
        any combination of bedroom count, city, or budget preferences. Always use 
        this tool before answering any property-specific query — do not rely on 
        memory or prior context for listing data.

        Args:
            bhk (int, optional): Number of bedrooms. Accepted values: 1, 2, or 3.
            city (str, optional): City to search in. Must be one of:
                                "Ahmedabad", "Surat", "Mumbai", "Pune",
                                "Delhi NCR", "Bengaluru", "Hyderabad", "Chennai".
            max_price_inr (int, optional): Maximum listing price in INR (inclusive).

        Returns:
            list: A list of matching property listing objects. Each object contains
                fields such as listing_id, locality, property_type, carpet_area_sqft,
                listed_price_inr, possession_status, amenities, and nearby_landmarks.
                Returns an empty list if no listings match the criteria.

        Raises:
            ValueError: If all filters are None.
        """
        bhk = Listing.bhk
        city = Listing.city
        max_price_inr = Listing.max_price_inr
        
        print(f"Invoking get_listing_info with bhk={bhk}, city={city}, max_price_inr={max_price_inr}")
        
        if all(param is None for param in [bhk, city, max_price_inr]):
            raise ValueError("At least one filter (bhk, city, or max_price_inr) must be provided.")

        with open("knowledge_v2/06_property_listings.json", "r") as f:
            data = json.load(f)

        listings = data["listings"]
        filtered = []

        continue_search = interrupt(f"Search Json with following filters - bhk: {bhk}, city: {city}, max price: {max_price_inr}.\nType 'continue' to proceed with the search: ")
        
        if continue_search != "continue":
            print("Search interrupted by user.")
            return "wrong filters used, returning empty list"
        
        for item in listings:
            if bhk is not None and item["bhk"] != bhk:
                continue
            if city is not None and item["city"] != city:
                continue
            if max_price_inr is not None and item["listed_price_inr"] > max_price_inr:
                continue
            filtered.append(item)

        # returns only top 10 results
        return filtered[:10]
                
    @tool
    def calculate_emi(total_approx_cost_inr: int, 
                    down_payment_inr: int, 
                    interest_rate_percent: float, 
                    loan_tenure_years: int) -> float:
        """
        Calculates the monthly EMI (Equated Monthly Instalment) for a home loan
        based on the property cost, down payment, interest rate, and loan tenure.

        Use this tool when the user asks about monthly payments, loan affordability,
        or wants to understand the financial commitment of purchasing a specific property.
        Pull total_approx_cost_inr from the listing data returned by get_listing_info
        rather than asking the user for it directly.

        Args:
            total_approx_cost_inr (int): Total approximate cost of the property in INR,
                                        including stamp duty and registration charges.
                                        Available as total_approx_cost_inr in listing data.
            down_payment_inr (int): Amount the buyer will pay upfront in INR.
                                    The remaining amount becomes the loan principal.
            interest_rate_percent (float): Annual interest rate as a percentage (e.g. 8.75 for 8.75%).
                                        Refer to the Home Loan Guide for indicative rates by lender.
            loan_tenure_years (int): Loan repayment period in years. Typically between 5 and 30.

        Returns:
            float: The monthly EMI amount in INR, rounded to 2 decimal places.
        """
        print(f"Invoking calculate_emi with total_approx_cost_inr={total_approx_cost_inr}, down_payment_inr={down_payment_inr}, interest_rate_percent={interest_rate_percent}, loan_tenure_years={loan_tenure_years}")
        principal = total_approx_cost_inr - down_payment_inr
        
        monthly_interest_rate = (interest_rate_percent / 100) / 12
        
        total_months = loan_tenure_years * 12
        
        # if interest rate is 0
        if monthly_interest_rate == 0:
            return principal / total_months
        
        emi = (principal * monthly_interest_rate * (1 + monthly_interest_rate) ** total_months) / ((1 + monthly_interest_rate) ** total_months - 1)
        
        return round(emi, 2)

    def get_tool_list():
        return [Tools.search_knowledge_base, Tools.get_listing_info, Tools.calculate_emi]
