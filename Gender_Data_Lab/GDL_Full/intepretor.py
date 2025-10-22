import openai
from . import vars

# Set API key
openai.api_key = vars.key()


def ask_gpt(prompt):
    """
    Sends a query to OpenAI's GPT API and returns the response.
    Compatible with OpenAI Python library v2.1.0
    """
    response = openai.chat.completions.create(
        model="gpt-4o-mini",  # Change to your desired model
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


def interpret(query):
    """
    Interprets table analysis results professionally.
    """
    context = """
    Here is a table containing analysis results.
    Interpret them professionally.
    Use only provided numbers and naming.
    Use few words between 50 - 150.
    Always add a percentage sign when talking about numbers in percentage.
    Always remove this reading statement 'The analysis reveals'.
    Always remember to paraphrase the words when asked.
    """

    # Generate the GPT query
    full_query = f"{context}\nTable: {query}"
    return ask_gpt(full_query)


def interpret_indicator(query):
    """
    Interprets simple dictionary analysis results professionally.
    """
    context = """
    Here you will get a simple dictionary containing analysis results.
    Interpret them professionally.
    Use only provided numbers and naming.
    Use few words between 50 - 70.
    Always add a percentage sign when talking about numbers in percentage.
    Always remove this reading statement 'The analysis reveals' or 'The data'.
    Always remember to paraphrase the words when asked.
    """

    # Generate the GPT query
    full_query = f"{context}\nDictionary: {query}"
    return ask_gpt(full_query)
