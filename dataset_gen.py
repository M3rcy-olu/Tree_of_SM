import requests
import transformers
from transformers import AutoTokenizer
import torch
import numpy as np
import pandas as pd
import fitz
import os
import re
import json
import arxiv
from google import genai


################################################################
#Initialize Google Client
################################################################
google_token = ""
# Initialize Google Gemini client with the token
client = genai.Client(api_key=google_token)  

# Load previously seen papers if the file exists
try:
    with open("./seen_papers.txt", "r") as f:
        seen_papers = set(line.strip() for line in f if line.strip())
except FileNotFoundError:
    seen_papers = set()
    
skipped_papers = set()
################################################################
#Functions
################################################################
def get_arxiv_pdf_links(query, max_results=100):
    '''
    Get Research paper links from arxiv, return as a list of urls
    '''
    client = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.LastUpdatedDate
    )

    print('getting pdf links')
    pdf_links = []
    for result in client.results(search):
        if result.pdf_url:
            pdf_links.append(result.pdf_url)

    return pdf_links
    # return pdf_links

def donwload_pdf(url, name):
    '''
    Download the pdfs into research_papers folder.
    '''
    response = requests.get(url)
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as err:
        print(err)
        return False
    os.makedirs("./research_papers", exist_ok=True)
    with open(f"./research_papers/{name}", "wb") as f:
        for chunck in response.iter_content(chunk_size=8192):
            f.write(chunck)
    return True

def format_json(json_str):
    """
    Clean and validate JSON string from LLM output.
    Handles markdown code blocks and escapes special characters.
    """
    # Remove markdown code block markers
    clean = re.sub(r"```(?:json)?", "", json_str).strip("`\n ")
    
    try:
        # Try to parse as JSON first (in case it's already valid)
        json.loads(clean)
        return clean
    except json.JSONDecodeError:
        # If not valid JSON, try to fix common issues
        try:
            # Handle unescaped backslashes in LaTeX/math notation
            # This is a simplified approach - for production, consider a more robust solution
            fixed = re.sub(r'(?<!\\)\\([^"\\/bfnrtu])', r'\\\\\1', clean)
            
            # Try parsing again
            json.loads(fixed)
            return fixed
        except json.JSONDecodeError as e:
            print(f"Error fixing JSON: {e}")
            print("Paper Skipped")
            skipped_papers.add(name)
            return ""

def generate_text_google(prompt):
    '''
    Generates Output from Google Gemma model given a prompt and returns output as text
    '''

    response = client.models.generate_content(
        # model="gemma-3-27b-it",
        # model = "gemini-2.5-flash-lite-preview-06-17",
        model = "gemini-2.5-pro", 
        contents=prompt,
    )
    return response.text


def sections_prompt(paper_text):
    '''
    Sections a research paper into its components and returns it as JSON
    
    Args:
        paper_text (str): The full text of the research paper to be sectioned
        
    Returns:
        str: JSON string containing the sectioned paper
    '''
    # Read the prompt from the markdown file
    try:
        with open('prompts/section_prompt.md', 'r') as f:
            prompt_template = f.read()
    except FileNotFoundError:
        raise FileNotFoundError("Could not find the section prompt file at 'prompts/section_prompt.md'")
    
    # Combine the prompt template with the paper text
    full_prompt = f"{prompt_template}\n\n{paper_text}"
    
    print("Getting LLM Response to section paper")
    response = generate_text_google(full_prompt)
    print("LLM Response received")
    # print("-" * 50)
    # print(response)
    # print("-" * 50)
    print("Done sectioning paper")
    
    return response

def generate_paper_tuples(paper_json):
    '''
    getting (q, c, d, m) tuples from json structure of the paper
    '''
    try:
        with open('prompts/tuples_prompt.md', 'r') as f:
            prompt_template = f.read()
    except FileNotFoundError:
        raise FileNotFoundError("Could not find the section prompt file at 'prompts/tuples_prompt.md'")
    
    full_prompt = f"{prompt_template}\n\n{paper_json}"

    print("Getting LLM Response to paper tuples")
    response = generate_text_google(full_prompt)
    # print(response)
    try:
        response_json = json.loads(format_json(response))
    except json.JSONDecodeError:
        print("skipped paper")
        skipped_papers.add(name)
        return ""
    print("done")
    return response_json
#######################################################################
#Main Loop
#######################################################################

if __name__ == "__main__":
    keywords_list = [
    "Algorithmic Trading",
    "High-Frequency Trading",
    "Market Microstructure",
    "Risk Management",
    "Portfolio Optimization",
    "Factor Models",
    "Alpha Generation",
    # "Machine Learning in Finance",
    "Time Series Forecasting",
    "Stochastic Processes",
    "Monte Carlo Simulation",
    "Option Pricing Models",
    "Reinforcement Learning for Trading",
    "Financial Econometrics",
    "Order Flow Analysis",
    "Sentiment Analysis in Finance",
    "Behavioral Finance",
    # "Alternative Data in Trading"
]
    pdf_urls = []
    for keyword in keywords_list:
        pdf_urls.extend(get_arxiv_pdf_links(keyword, 100))
    print(pdf_urls)

    for url in pdf_urls:
        name = url.split("/")[-1]
        if name not in seen_papers:
            
            if donwload_pdf(url, f"{name}.pdf"):
                paper_text = ""
                with fitz.open(f"./research_papers/{name}.pdf") as doc:
                    for page in doc:
                        paper_text += page.get_text()

                # print(paper_text)
                print('donwloaded paper: ', name)

                #convert the paper to tuple
                paper_json = sections_prompt(paper_text)
                paper_tuples = generate_paper_tuples(paper_json)
                
                #save tuples to json file
                # First, check if the file exists and read existing data
                try:
                    with open("./tuples_json_0.2.json", "r") as f:
                        existing_data = json.load(f)
                    if not isinstance(existing_data, list):  # If it's not a list, make it one
                        existing_data = [existing_data]
                except (FileNotFoundError, json.JSONDecodeError):
                    # If file doesn't exist or is empty/invalid, start with an empty list
                    existing_data = []

                # Append the new data
                existing_data.append(paper_tuples)

                # Write everything back to the file
                with open("./tuples_json_0.2.json", "w") as f:
                    json.dump(existing_data, f, indent=4)
                
                seen_papers.add(name)

                with open("./seen_papers.txt", "w") as f:
                    for paper in seen_papers:
                        f.write(f"{paper}\n")