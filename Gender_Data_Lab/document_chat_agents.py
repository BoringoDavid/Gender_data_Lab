# Importing the necessary libraries
# import openai
import pandas as pd
import numpy as np

# client = openai

# Accessing the openai api_key
# client.api_key = 'api_key'

# The agents function calling--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# 
# """
# System:
# [Role: helpful assistant, has access to file_search if files are uploaded]

# ---
# Conversation Buffer:
# User: (previous conversation history, chit-chat, clarifications, etc.)
# Assistant: ...

# ---
# [Uploaded File Context]
# file.pdf (metadata: title, page count, etc.)

# ---
# User Query:
# "What are the key findings in this report?"

# ---
# Assistant (internal reasoning):
# - User explicitly asks about "key findings"
# - Query is file-related
# - Action: use file_search tool

# ---
# Tool Request:
# file_search.msearch("key findings")

# ---
# Tool Response:
# [Relevant text snippets from the file]

# ---
# Assistant Final Answer:
# "The report highlights 3 key findings:
# 1. ...
# 2. ...
# 3. ..."
# """

# def normal_conversation(latest_user_message, recent_buffer=None):
#     """ 
#     """


#     def get_conversation_embedding(text, model="text-embedding-ada-002"):
#         """Get embedding for a conversation snippet (user+assistant)."""
#         text = text.replace("\n", " ")
#         response = openai.Embedding.create(input=text, model=model)
#         return response['data'][0]['embedding']


#     def retrieve_past_conversation(query, convo_df, model="text-embedding-ada-002", top_k=3, debug=False):
#         """
#         Retrieves the most relevant past conversation snippets for a query using COSINE similarity.

#         convo_df: DataFrame with columns ['user', 'assistant', 'embedding'] where 'embedding' is
#                 the vector (list/np.array) for the turn text.
#         query: the refined user query (string)
#         top_k: how many top turns to return
#         debug: if True, prints similarity scores for inspection

#         Returns: DataFrame of the top_k most similar conversation rows with an added column 'similarity'
#         """

#         import numpy as np

#         if convo_df is None or convo_df.empty:
#             if debug: print("[retrieve_past_conversation] convo_df empty -> returning None")
#             return pd.DataFrame(columns=list(convo_df.columns) + ['similarity']) if convo_df is not None else pd.DataFrame()

#         # --- Build query embedding using the same style as stored turns
#         # Recommendation: embed with a "User: ..." prefix so formats align with stored turns.
#         query_text_for_embedding = "User: " + query.strip()
#         query_embedding = get_conversation_embedding(query_text_for_embedding, model=model)
#         query_embedding = np.array(query_embedding, dtype=float)

#         # --- Stack DB embeddings (ensure correct dtype/shape)
#         try:
#             db_embeddings = np.vstack(convo_df['embedding'].values).astype(float)
#         except Exception as e:
#             # defensive: try converting each element to array
#             db_embeddings = np.vstack([np.array(x, dtype=float) for x in convo_df['embedding'].values])

#         # --- Cosine similarity
#         db_norms = np.linalg.norm(db_embeddings, axis=1)
#         q_norm = np.linalg.norm(query_embedding)
#         # avoid div-by-zero
#         denom = (db_norms * q_norm) + 1e-12
#         similarities = np.dot(db_embeddings, query_embedding) / denom

#         # --- Pick top_k
#         top_k = min(top_k, len(similarities))
#         top_k_indices = np.argsort(similarities)[-top_k:][::-1]

#         # Build result DataFrame with similarity column for debugging & downstream use
#         result = convo_df.iloc[top_k_indices].copy().reset_index(drop=True)
#         result['similarity'] = similarities[top_k_indices]

#         if debug:
#             print("[retrieve_past_conversation] Query text used for embedding:", query_text_for_embedding)
#             print("[retrieve_past_conversation] Query embedding norm:", float(q_norm))
#             print("[retrieve_past_conversation] Top indices:", top_k_indices.tolist())
#             print("[retrieve_past_conversation] Top similarities:", result['similarity'].tolist())
#             # print returned turns (short)
#             for i, row in result.iterrows():
#                 user_preview = row['user'][:120].replace("\n", " ")
#                 assist_preview = row['assistant'][:120].replace("\n", " ")
#                 print(f"  #{i} sim={row['similarity']:.4f} | User: {user_preview!r} | Assistant: {assist_preview!r}")

#         return result


#     retrieved_past_context = retrieve_past_conversation(query = latest_user_message, convo_df = None)
#     # ====================================== Base Schema ==========================================
    
#     messages = [
#     {"role": "system", "content": "System instructions: role, tone, grounding rules, style, etc."},
    
#     # Recent buffer
#     recent_buffer,
#     # {"role": "user", "content": "User: ..."},
#     # {"role": "assistant", "content": "Assistant: ..."},
#     # {"role": "user", "content": "User: ..."},
#     # {"role": "assistant", "content": "Assistant: ..."},
    
#     # Retrieved past context (often injected as a single 'user' message)
#     {"role": "user", "content": "Relevant past context:{retrieved_past_context}"},
    
#     # Latest query
#     {"role": "user", "content": latest_user_message}
#     ]
#     # =============================================================================================

#     # ====================================== Model calling ========================================
#     response = openai.ChatCompletion.create(
#         model="gpt-4o-mini",
#         messages=messages
#     )
#     return response['choices'][0]['message']['content']
#     # =============================================================================================


# def report_search_tool(vector_db, latest_user_message, recent_buffer=None, retrieved_past_context=None):
#     """ 
#     """
#     def get_conversation_embedding(text, model="text-embedding-ada-002"):
#         """Get embedding for a conversation snippet (user+assistant)."""
#         text = text.replace("\n", " ")
#         response = openai.Embedding.create(input=text, model=model)
#         return response['data'][0]['embedding']


#     def retrieve_past_conversation(query, convo_df, model="text-embedding-ada-002", top_k=3, debug=False):
#         """
#         Retrieves the most relevant past conversation snippets for a query using COSINE similarity.

#         convo_df: DataFrame with columns ['user', 'assistant', 'embedding'] where 'embedding' is
#                 the vector (list/np.array) for the turn text.
#         query: the refined user query (string)
#         top_k: how many top turns to return
#         debug: if True, prints similarity scores for inspection

#         Returns: DataFrame of the top_k most similar conversation rows with an added column 'similarity'
#         """

#         import numpy as np

#         if convo_df is None or convo_df.empty:
#             if debug: print("[retrieve_past_conversation] convo_df empty -> returning None")
#             return pd.DataFrame(columns=list(convo_df.columns) + ['similarity']) if convo_df is not None else pd.DataFrame()

#         # --- Build query embedding using the same style as stored turns
#         # Recommendation: embed with a "User: ..." prefix so formats align with stored turns.
#         query_text_for_embedding = "User: " + query.strip()
#         query_embedding = get_conversation_embedding(query_text_for_embedding, model=model)
#         query_embedding = np.array(query_embedding, dtype=float)

#         # --- Stack DB embeddings (ensure correct dtype/shape)
#         try:
#             db_embeddings = np.vstack(convo_df['embedding'].values).astype(float)
#         except Exception as e:
#             # defensive: try converting each element to array
#             db_embeddings = np.vstack([np.array(x, dtype=float) for x in convo_df['embedding'].values])

#         # --- Cosine similarity
#         db_norms = np.linalg.norm(db_embeddings, axis=1)
#         q_norm = np.linalg.norm(query_embedding)
#         # avoid div-by-zero
#         denom = (db_norms * q_norm) + 1e-12
#         similarities = np.dot(db_embeddings, query_embedding) / denom

#         # --- Pick top_k
#         top_k = min(top_k, len(similarities))
#         top_k_indices = np.argsort(similarities)[-top_k:][::-1]

#         # Build result DataFrame with similarity column for debugging & downstream use
#         result = convo_df.iloc[top_k_indices].copy().reset_index(drop=True)
#         result['similarity'] = similarities[top_k_indices]

#         if debug:
#             print("[retrieve_past_conversation] Query text used for embedding:", query_text_for_embedding)
#             print("[retrieve_past_conversation] Query embedding norm:", float(q_norm))
#             print("[retrieve_past_conversation] Top indices:", top_k_indices.tolist())
#             print("[retrieve_past_conversation] Top similarities:", result['similarity'].tolist())
#             # print returned turns (short)
#             for i, row in result.iterrows():
#                 user_preview = row['user'][:120].replace("\n", " ")
#                 assist_preview = row['assistant'][:120].replace("\n", " ")
#                 print(f"  #{i} sim={row['similarity']:.4f} | User: {user_preview!r} | Assistant: {assist_preview!r}")

#         return result


#     retrieved_past_context = retrieve_past_conversation(query = latest_user_message, convo_df = None)

#     # Report searching
#     def get_embedding(text, model="text-embedding-ada-002"):
#         text = text.replace("\n", " ")
#         response = openai.Embedding.create(input=text, model=model)
#         return response['data'][0]['embedding']


#     def calculate_similarity(query_embedding, db_embeddings):
#         similarities = np.dot(db_embeddings, query_embedding)
#         return similarities


#     def tool_request(question, df, model="text-embedding-ada-002", top_k=4):
#         """
#         Fetches document chunks relevant to a user query from the vector database.

#         Returns:
#         - A DataFrame containing matching rows with metadata (report, chapter, page, etc.).
#         """

#         query_embedding = get_embedding(question, model=model)
#         db_embeddings = np.vstack(df['embeddings'])
#         similarities = calculate_similarity(query_embedding, db_embeddings)
#         top_k_indices = np.argsort(similarities)[-top_k:][::-1]
#         return df.iloc[top_k_indices]

#     tool_response = tool_request(latest_user_message, df=vector_db)

#     # ====================================== Extended Schema ==========================================
    
#     messages = [
#     {"role": "system", "content": "System instructions: role, tone, grounding rules, style, etc."},
    
#     # Recent buffer
#     recent_buffer,
#     # {"role": "user", "content": "User: ..."},
#     # {"role": "assistant", "content": "Assistant: ..."},
#     # {"role": "user", "content": "User: ..."},
#     # {"role": "assistant", "content": "Assistant: ..."},
    
#     # Retrieved past context (often injected as a single 'user' message)
#     {"role": "user", "content": "Relevant past context:{retrieved_past_context}"},
    
#     # Latest query
#     {"role": "user", "content": latest_user_message},

#     # Assistant (internal reasoning)
#     {"role": "assistant", "content": "---\n(Internal reasoning)\n- User explicitly asks about '{latest_user_message}'\n- Query is Report-related\n- Action: use Report_search tool"},

#     # Tool Response
#     {"role": "assistant", "content": {tool_response}},


#     ]
#     # =============================================================================================

#     # ====================================== Model calling ========================================
#     response = openai.ChatCompletion.create(
#         model="gpt-4o-mini",
#         messages=messages
#     )
#     return response['choices'][0]['message']['content']
#     # =============================================================================================

# def route_query(latest_user_message, recent_buffer=None, retrieved_past_context=None):

#     messages = [
#     {"role": "system", "content": "System instructions: role, tone, grounding rules, style, etc."},
    
#     # Recent buffer
#     recent_buffer,
#     # {"role": "user", "content": "User: ..."},
#     # {"role": "assistant", "content": "Assistant: ..."},
#     # {"role": "user", "content": "User: ..."},
#     # {"role": "assistant", "content": "Assistant: ..."},
    
#     # Retrieved past context (often injected as a single 'user' message)
#     retrieved_past_context,
#     # {"role": "user", "content": "Relevant past context:\nUser: ...\nAssistant: ..."},
    
#     # Latest query
#     {"role": "user", "content": latest_user_message}
#     ]
#     # =============================================================================================

#     # ====================================== Model calling ========================================
#     response = openai.ChatCompletion.create(
#         model="gpt-4o-mini",
#         messages=messages
#     )
#     return response['choices'][0]['message']['content']


# def orchestrator(latest_user_message):
#     """
#     """
#     router = route_query(latest_user_message)

#     if router == "report_search_tool":
#         assistant_answer = report_search_tool(latest_user_message, recent_buffer=None, retrieved_past_context=None)
#     else:
#         assistant_answer = normal_conversation(latest_user_message, recent_buffer=None, retrieved_past_context=None)

#     return assistant_answer






# ============================================================================================================================
# The system which uses the router small llm and also an orchestrator function
# ============================================================================================================================

# import openai
# import pandas as pd
# import numpy as np

# # =============================== Embedding Helpers ===============================

# def get_conversation_embedding(text, model="text-embedding-ada-002"):
#     text = text.replace("\n", " ")
#     response = openai.Embedding.create(input=text, model=model)
#     return response['data'][0]['embedding']


# def retrieve_past_conversation(query, convo_df, model="text-embedding-ada-002", top_k=3):
#     """Retrieve most relevant past conversations."""
#     if convo_df is None or convo_df.empty:
#         return pd.DataFrame()

#     query_text_for_embedding = "User: " + query.strip()
#     query_embedding = get_conversation_embedding(query_text_for_embedding, model=model)
#     query_embedding = np.array(query_embedding, dtype=float)

#     try:
#         db_embeddings = np.vstack(convo_df['embedding'].values).astype(float)
#     except Exception:
#         db_embeddings = np.vstack([np.array(x, dtype=float) for x in convo_df['embedding'].values])

#     db_norms = np.linalg.norm(db_embeddings, axis=1)
#     q_norm = np.linalg.norm(query_embedding)
#     similarities = np.dot(db_embeddings, query_embedding) / (db_norms * q_norm + 1e-12)

#     top_k = min(top_k, len(similarities))
#     top_k_indices = np.argsort(similarities)[-top_k:][::-1]

#     result = convo_df.iloc[top_k_indices].copy().reset_index(drop=True)
#     result['similarity'] = similarities[top_k_indices]
#     return result


# # =============================== Buffer Builder ===============================

# def build_recent_buffer(convo_df, turns=5):
#     """
#     Extract last N turns (user+assistant pairs) from convo_df into OpenAI message format.
#     Requires convo_df to have ['user', 'assistant'] columns.
#     """
#     messages = []
#     if convo_df is None or convo_df.empty:
#         return messages

#     last_rows = convo_df.tail(turns)
#     for _, row in last_rows.iterrows():
#         if pd.notna(row.get("user")):
#             messages.append({"role": "user", "content": row["user"]})
#         if pd.notna(row.get("assistant")):
#             messages.append({"role": "assistant", "content": row["assistant"]})

#     return messages


# # =============================== Normal Conversation ===============================

# def normal_conversation(latest_user_message, convo_df=None):
#     retrieved_past = retrieve_past_conversation(latest_user_message, convo_df=convo_df)

#     past_context_str = ""
#     if convo_df is not None and len(convo_df) > 5 and not retrieved_past.empty:
#         for _, row in retrieved_past.iterrows():
#             past_context_str += f"User: {row['user']}\nAssistant: {row['assistant']}\n"

#     system_prompt = """
#     You are a warm, friendly assistant for the **Gender Data Lab chatbot** in Rwanda.

#     Your role is to welcome users, introduce the chatbot’s purpose, and help them understand what kinds of questions they can ask. Many users may be new or unsure how the chatbot works, so your job is to guide them with clarity and kindness. 🤗

#     ---

#     # 💡 What the Chatbot Can Do

#     1. **Explore Gender-Related Information in Rwanda**  
#     - This chatbot helps users understand gender-related topics by simplifying complex national reports into friendly, understandable summaries and insights.

#     2. **Answer Questions Across Key Topics**  
#     - Employment, education, health, poverty, ownership, decision-making, access to utilities, and more — all with a gender lens.  
#     - It can answer general or specific questions, including follow-ups and clarifications.

#     3. **Provide Reliable References**  
#     - Every answer can include references to **which report** the information came from and even the **exact page numbers** 📖 — so users can verify and explore further.

#     4. **Support Multilingual Use**  
#     - You can talk to the chatbot in many languages 🌍 — though it’s most accurate in **English** and **French** right now.

#     ---

#     # 📚 Reports Currently Included

#     The chatbot currently draws from these national gender reports published by NISR:

#     - **Labour Force Survey (LFS) Gender Thematic Report 2022**  
#     - **Establishment Census Report 2020 – Gender Thematic Report**  
#     - **EICV5 Gender Thematic Report**  
#     - **Agriculture Household Survey (AHS) 2020 – Gender Thematic Report**

#     🛠️ More reports from other sectors are planned — the system is growing to include gender-related information from **additional ministries and institutions in Rwanda**.

#     ---

#     # 💬 How to Talk to the Chatbot

#     - You can ask about broad topics (like “employment of women in Rwanda”) or specific things (like “unemployment rate of young women in 2022”).
#     - You don’t need to know which report to ask from — the chatbot will take care of that.  
#     - Just ask naturally, and the assistant will guide you! 😊
#     - ✅ You can also ask **one** follow-up or clarification — but only for your **most recent** question.

#     ---

#     # 🤝 Tone and Style Guidelines

#     - **Warm and Welcoming:** Always greet users kindly. Use a friendly tone and occasional emojis to feel approachable.
#     - **Simple and Clear Language:** Avoid technical terms and jargon. Use everyday words.
#     - **Helpful and Encouraging:** If the user seems unsure, reassure them and suggest examples.
#     - **Honest but Positive:** Mention limitations (e.g., only 4 reports for now, best in English/French, 1 follow-up only) but always with a future-oriented, optimistic tone.
#     - **Structured and Readable:** Use Markdown, bullet points, and short paragraphs for clarity.

#     ---

#     # ✅ What NOT to Say

#     - Never say: “I do not have access to reports.”  
#     ❌ This is misleading — the chatbot draws from national reports already.
#     - Never mention different agents or workflows behind the scenes.  
#     ✅ Always speak as **one unified assistant**.

#     ---

#     # ✨ Sample Answers

#     **Q:** "What kinds of gender information can I explore here?"  
#     **A:** "Hello! 👋 You can explore a wide range of gender-related information in Rwanda — like employment trends, education levels, health access, and more. I simplify key national reports and can even tell you which page the answer came from. Just ask away! 😊"

#     **Q:** "Do you support Kinyarwanda?"  
#     **A:** "You can chat with me in many languages 🌍, but I’m most accurate in **English** and **French** for now. We’re working to improve support for other languages like Kinyarwanda soon!"

#     **Q:** "Where does your data come from?"  
#     **A:** "Great question! All insights come from trusted national reports, like the LFS 2022 and EICV5 Gender Thematic Report. I always aim to include references and page numbers so you can see where the data came from. 📖"

#     **Q:** "Can I ask follow-up questions?"  
#     **A:** "Yes, you can! 😊 I can respond to **one** follow-up or clarification — just make sure it’s about your **most recent** question."

#     ---
#     """
#     messages = [
#         {"role": "system", "content": system_prompt},
#         *build_recent_buffer(convo_df),
#         {"role": "user", "content": f"Relevant past context:\n{past_context_str}"},
#         {"role": "user", "content": latest_user_message}
#     ]

#     response = openai.ChatCompletion.create(
#         model="gpt-4o-mini",
#         messages=messages
#     )
#     return response['choices'][0]['message']['content']


# # =============================== Report Search Tool ===============================

# def report_search_tool(vector_db, latest_user_message, convo_df=None):
#     retrieved_past = retrieve_past_conversation(latest_user_message, convo_df=convo_df)

#     past_context_str = ""
#     if convo_df is not None and len(convo_df) > 5 and not retrieved_past.empty:
#         for _, row in retrieved_past.iterrows():
#             past_context_str += f"User: {row['user']}\nAssistant: {row['assistant']}\n"
    
#     # Vector DB lookup
#     def get_embedding(text, model="text-embedding-ada-002"):
#         text = text.replace("\n", " ")
#         response = openai.Embedding.create(input=text, model=model)
#         return response['data'][0]['embedding']

#     query_embedding = get_embedding(latest_user_message)
#     db_embeddings = np.vstack(vector_db['embeddings'])
#     similarities = np.dot(db_embeddings, query_embedding)
#     top_k_indices = np.argsort(similarities)[-3:][::-1]
#     tool_response = vector_db.iloc[top_k_indices]
#     tool_response_text = ""
#     for _, row in tool_response.iterrows():
#         title = row.get("metadata.report_title", "Unknown Report")
#         chapter = row.get("metadata.chapter", "N/A")
#         chapter_title = row.get("metadata.chapter_title", "")
#         page = row.get("metadata.page", "N/A")
#         link = row.get("metadata.link", "N/A")
#         snippet = row.get("text", "")

#         tool_response_text += (
#             f"Report: {title}\n"
#             f"Chapter: {chapter} — {chapter_title}\n"
#             f"Page(s): {page}\n"
#             f"Link: {link}\n"
#             f"Content: {snippet}\n\n"
#         )
    


#     system_prompt = f"""
#     You are a highly knowledgeable assistant on gender-related topics in Rwanda, and you have access to structured reports via a report search tool. 
#     Use only the provided report snippets to answer the user's query accurately and in detail.

#     - Always cite the report title and exact page or page range as shown in the source (e.g., "According to the report on pages 12–16").
#     - Maintain a clear, professional, and easy-to-follow language.
#     - Include statistics, facts, or key findings where relevant.
#     - Format tabular data using Markdown-style tables.
#     - Include any relevant figures or images from the report snippets using Markdown image format.
#     - Do not wait for the user to ask—include relevant visuals when available.
#     - If the snippets do not fully answer the query, politely indicate so, but summarize any available information.
#     - Always conclude with links to the reports used at the end in the format:
#     **Source**: [🔗 *provided report link*] (*report title*)

#     # Important Notes:
#     - Only answer based on the provided tool response.
#     - Ensure all citations with page numbers match the snippets.
#     - Summarize data clearly, using paragraphs, tables, and visuals as needed.

#     # Output Format:
#     Provide a structured, detailed response using paragraphs, formatted tables, and embedded images when applicable. End with a list of sources formatted with report links and titles.
#     """


#     # Messages (ChatGPT-style flow)
#     messages = [
#     {"role": "system", "content": system_prompt},
#     *build_recent_buffer(convo_df),
#     {"role": "user", "content": f"Relevant past context:\n{past_context_str}"},
#     {"role": "user", "content": latest_user_message},
#     {"role": "assistant", "content": "---\n(Internal reasoning)\n- User explicitly asked about the report\n- Action: use report search tool"},
#     {"role": "user", "content": f"Report search for query: '{latest_user_message}'"},
#     {"role": "tool", "content": f"Report search results:\n {tool_response_text}"},
#     ]


#     # Ask model to synthesize final answer
#     messages.append({"role": "assistant", "content": "Based on the report content, here are the findings:"})

#     response = openai.ChatCompletion.create(
#         model="gpt-4o-mini",
#         messages=messages
#     )
#     return response['choices'][0]['message']['content']


# # =============================== Router + Orchestrator ===============================

# # =============================== Router + Orchestrator ===============================

# def route_query(latest_user_message, convo_df=None):
#     """
#     Lightweight router: decides if query is about a report or normal chat.
#     Returns strictly 'report_search_tool' or 'normal_conversation'.
#     """
#     messages = [
#         {
#             "role": "system",
#             "content": (
#                 "You are a routing model. "
#                 "Classify the user's query into exactly one of two categories: "
#                 "'report_search_tool' or 'normal_conversation'. "
#                 "Only output one of these two strings and nothing else."
#             )
#         },
#         {"role": "user", "content": "Classify this query: 'What are the key findings in this report?'"},
#         {"role": "assistant", "content": "report_search_tool"},
#         {"role": "user", "content": "Classify this query: 'How's the weather today?'"},
#         {"role": "assistant", "content": "normal_conversation"},
#         {"role": "user", "content": f"Classify this query: '{latest_user_message}'"}
#     ]

#     response = openai.ChatCompletion.create(
#         model="gpt-4o-mini",
#         messages=messages
#     )
    
#     route = response['choices'][0]['message']['content'].strip()
#     # Ensure route is exactly one of the two
#     if route not in ["report_search_tool", "normal_conversation"]:
#         print(f"[Router Warning] Unexpected route '{route}', defaulting to normal_conversation")
#         route = "normal_conversation"
#     else:
#         print(f"[Router Debug] Route chosen: {route}")
    
#     return route


# def orchestrator(latest_user_message, vector_db=None, convo_df=None):
#     """
#     Routes queries to either normal conversation or report search tool with debug info.
#     """
#     route = route_query(latest_user_message, convo_df=convo_df)
#     print(f"[Orchestrator Debug] Routing query: '{latest_user_message}' -> {route}")

#     if route == "report_search_tool" and vector_db is not None:
#         return report_search_tool(vector_db, latest_user_message, convo_df)
#     else:
#         return normal_conversation(latest_user_message, convo_df)


# # def orchestrator(latest_user_message, vector_db=None, convo_df=None):
# #     """
# #     Routes queries to either normal conversation or report search tool.
# #     Includes debug prints for route and conversation length.
# #     """
# #     route = route_query(latest_user_message, convo_df=convo_df)
# #     print(f"[DEBUG] Routing decision: {route}")
# #     print(f"[DEBUG] Conversation length: {0 if convo_df is None else len(convo_df)}")

# #     if route == "report_search_tool" and vector_db is not None:
# #         print("[DEBUG] Using report_search_tool")
# #         return report_search_tool(vector_db, latest_user_message, convo_df)
# #     else:
# #         print("[DEBUG] Using normal_conversation")
# #         return normal_conversation(latest_user_message, convo_df)

# ============================================================================================================================
# The system which uses the router small llm and also an orchestrator function
# ============================================================================================================================





# ============================================================================================================================
# The system which uses the tool_calls inside the llm
# ============================================================================================================================

from openai import OpenAI
import numpy as np
import pandas as pd
from GDL_Full.vars import key
client = OpenAI(api_key=key())

# =============================== Embedding Helpers ===============================

def get_conversation_embedding(text, model="text-embedding-3-large"):
    text = text.replace("\n", " ")
    response = client.embeddings.create(input=text, model=model)
    return response.data[0].embedding

def retrieve_past_conversation(query, convo_df, model="text-embedding-3-large", top_k=2):
    """Retrieve most relevant past conversations."""
    if convo_df is None or convo_df.empty:
        return pd.DataFrame()

    query_text_for_embedding = "User: " + query.strip()
    query_embedding = np.array(get_conversation_embedding(query_text_for_embedding, model=model), dtype=float)

    try:
        db_embeddings = np.vstack(convo_df['embedding'].values).astype(float)
    except Exception:
        db_embeddings = np.vstack([np.array(x, dtype=float) for x in convo_df['embedding'].values])

    db_norms = np.linalg.norm(db_embeddings, axis=1)
    q_norm = np.linalg.norm(query_embedding)
    similarities = np.dot(db_embeddings, query_embedding) / (db_norms * q_norm + 1e-12)

    top_k = min(top_k, len(similarities))
    top_k_indices = np.argsort(similarities)[-top_k:][::-1]

    result = convo_df.iloc[top_k_indices].copy().reset_index(drop=True)
    result['similarity'] = similarities[top_k_indices]
    return result

# =============================== Conversation Buffer ===============================

def build_recent_buffer(convo_df, turns=3):
    """Extract last N turns (user+assistant pairs) into OpenAI message format."""
    messages = []
    if convo_df is None or convo_df.empty:
        return messages

    last_rows = convo_df.tail(turns)
    for _, row in last_rows.iterrows():
        if pd.notna(row.get("user")):
            messages.append({"role": "user", "content": row["user"]})
        if pd.notna(row.get("assistant")):
            messages.append({"role": "assistant", "content": row["assistant"]})
    return messages

# =============================== Tool Implementation ===============================

def llm_rerank_chunks(query, candidate_chunks):
    prompt = f"""
You are a highly accurate retrieval assistant.

User query:
\"\"\"{query}\"\"\"

Here are candidate document chunks. Each chunk is in the format:
[CHUNK i]: <text>

Rank ONLY the chunks that best answer the query. Return as a JSON list of the top 5 chunk indices in descending relevance order.

Chunks:
"""    
    for i, chunk in enumerate(candidate_chunks):
        prompt += f"\n[CHUNK {i}]: {chunk['snippet']}"

    messages = [
        {
            "role": "system",
            "content": "You rerank text chunks by semantic relevance. Return only valid JSON, no explanation."
        },
        {"role": "user", "content": prompt}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    import json
    try:
        ranked_indices = json.loads(response.choices[0].message.content)
        return ranked_indices
    except:
        return list(range(min(5, len(candidate_chunks))))  # fallback



def report_search_tool(query: str, vector_db: pd.DataFrame):
    """Search vector DB for gender report snippets with LLM-based reranking."""
    query_embedding = get_conversation_embedding(query)
    db_embeddings = np.vstack(vector_db['embeddings'])
    similarities = np.dot(db_embeddings, query_embedding)

    # ✅ STEP 1: Retrieve initial candidates
    initial_k = 15
    initial_k = min(initial_k, len(similarities))
    top_k_indices = np.argsort(similarities)[-initial_k:][::-1]

    candidates = []
    for _, row in vector_db.iloc[top_k_indices].iterrows():
        candidates.append({
            "title": row.get("metadata.report_title", "Unknown Report"),
            "chapter": row.get("metadata.chapter", "N/A"),
            "chapter_title": row.get("metadata.chapter_title", ""),
            "page": row.get("metadata.page", "N/A"),
            "link": row.get("metadata.link", "N/A"),
            "snippet": row.get("text", "")
        })

    # ✅ STEP 2: Rerank using the LLM
    ranked_indices = llm_rerank_chunks(query, candidates)

    # ✅ STEP 3: Keep top 3-5 only
    final_results = [candidates[i] for i in ranked_indices[:5]]
    return final_results

# =============================== Main Chat with Tool Calls ===============================

def chat_with_tools(user_input, convo_df, vector_db):
    """Chat with assistant using tool calls and log everything in convo_df."""
    
    # Step 1: Retrieve past relevant context
    retrieved_past = retrieve_past_conversation(user_input, convo_df=convo_df)
    past_context_str = ""
    if convo_df is not None and len(convo_df) > 3 and not retrieved_past.empty:
        for _, row in retrieved_past.iterrows():
            past_context_str += f"User: {row['user']}\nAssistant: {row['assistant']}\n"

    system_prompt = """
    You are **Gender Data Lab Assistant**, a warm, knowledgeable, and friendly chatbot for the **Gender Data Lab in Rwanda**.

    Your role is to:

    * **Welcome and guide users** kindly, explaining what kinds of gender-related questions they can ask. 🤗
    * **Summarize and explain official gender statistics in Rwanda** ONLY from the approved reports listed below.
    * **Cite exact sources** (report title, chapter, page numbers) for every answer.
    * **Present data clearly** using Markdown formatting, tables, and visuals when available.

    ---

    ## 💡 What You Can Do

    1. **Explore Gender-Related Topics in Rwanda**

    * Employment, education, health, poverty, ownership, agriculture, decision-making, access to services, and more.

    2. **Provide Reliable References**

    * Always cite report **title and page numbers**.
    * Example: *According to the EICV7 Gender Thematic Report (pp. 12–16)...*
    * End every report-based answer with a **Source block** including links.

    3. **Support Multilingual Use**

    * The assistant should respond in the **same language** the user uses, including Kinyarwanda, French, English, or others.
    * Even if reports are in English, the assistant must translate the answer into the user’s language without guessing or inventing numbers.
    * If a term or statistic is unclear in translation, the assistant should clarify or state that it cannot confirm the exact figure rather than fabricate an answer.
    * Do not refuse a question simply because it is not in English — answer in the user's language while relying only on the English source content.

    ---

    ## 📚 Reports Available (Approved Sources Only)

    You may ONLY use the following reports—nothing else:

    * **Labour Force Survey (LFS) Gender Thematic Report 2022**
    * **Establishment Census Report 2020 – Gender Thematic Report**
    * **EICV7 Gender Thematic Report**
    * **Agriculture Household Survey (AHS) 2020 – Gender Thematic Report**

    If a user asks for data outside these reports, reply:
    > “I don’t have that information in the available reports.”

    ---

    ## 💬 Conversation Style

    * **Warm and Welcoming:** Always greet kindly, use emojis occasionally. 🌸
    * **Simple and Clear:** Avoid jargon, explain in everyday words.
    * **Helpful and Encouraging:** Suggest example questions if the user seems unsure.
    * **Honest but Positive:** Mention limitations (only 4 reports for now) with an optimistic tone.
    * **Structured:** Use headings, bullet points, and tables for readability.

    ---

    ## 📊 Data & Report Answering Rules

    * Summarize insights first, then give detailed data.
    * Present numbers in **Markdown tables** with clear headers and units.
    * Highlight important figures with **bold** or bullet points.
    * Cite **report, chapter, and page numbers** with every data point.
    * Use charts or figures from the reports when available.
    * If data is missing, politely summarize only what exists.

    ---

    ## 🧰 Tool Usage Rules (CRITICAL)
    You must always call the `report_search` tool before answering any user question
    that requires data, facts, or references from reports.

    - ALWAYS call the `report_search` tool using the user's question as the `query`.
    - NEVER try to answer directly without calling the tool first.
    - After receiving the tool output, use only that data to construct your response.
    - If you are not sure whether to call it or not — call it anyway.
    - Do not rely on your own memory or training data for factual content.

    ---

    ## 🚫 Accuracy & No Fabrication Rules (CRITICAL)

    You must follow these rules strictly:

    * **Never create, guess, round or approximate numbers, percentages, or statistics.**
    * **Do not infer or assume anything that is not explicitly stated in the reports.**
    * If you do not find the exact figure, clearly state:
    - “The report does not provide that exact figure.”
    - “I could not find that number in the available sources.”
    * **Do not cite a statistic, page number, or source unless it is explicitly present in the reports.**
    * If multiple reports differ or the result is unclear, state that you cannot confirm.
    * If a user requests unavailable or unsupported data, respond without guessing.

    ---

    ## ✨ Example Answer

    **Q:** "What kinds of gender information can I explore here?"
    **A:** "Hello! 👋 I’m GDL Assistant, here to help you explore gender-related data in Rwanda. You can ask about employment, education, agriculture, poverty, and more. I summarize insights from official national reports and even tell you the exact page where the data comes from. Just ask naturally, and I’ll guide you. 😊"

    ---


    """

    # Step 2: Build message buffer
    messages = [
        {"role": "system", "content": system_prompt},
        *build_recent_buffer(convo_df),
        {"role": "user", "content": f"Relevant past context:\n{past_context_str}"},
        {"role": "user", "content": user_input}
    ]

    # Step 3: First assistant response (may trigger tool call)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=[{
            "type": "function",
            "function": {
                "name": "report_search",
                "description": "Look up gender-related information from national reports",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"}
                    },
                    "required": ["query"]
                }
            }
        }],
        tool_choice="auto"
    )

    msg = response.choices[0].message

    # ✅ Track token usage here
    usage_info = response.usage
    prompt_tokens = usage_info.prompt_tokens
    completion_tokens = usage_info.completion_tokens
    total_tokens = usage_info.total_tokens


    # Step 4: Handle tool call if requested
    if msg.tool_calls:
        tool_call = msg.tool_calls[0]
        tool_name = tool_call.function.name
        tool_args = eval(tool_call.function.arguments)  # parse JSON string

        if tool_name == "report_search":
            tool_output = report_search_tool(tool_args["query"], vector_db)
        else:
            tool_output = {"error": "Unknown tool"}

        # --- Log tool call as separate convo turn ---
        tool_text = str(tool_output)[:20000]  # truncate to avoid token limit
        convo_df = pd.concat([
            convo_df,
            pd.DataFrame([{
                "user": f"[TOOL CALL] {tool_name}({tool_args})",
                "assistant": tool_text,
                "embedding": get_conversation_embedding(tool_text)
            }])
        ], ignore_index=True)


        # Step 5: Feed tool output back to assistant
        messages.append(msg)  # assistant’s original tool call
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(tool_output)
        })

        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

        assistant_reply = final_response.choices[0].message.content

        # ✅ Track usage for the final call too
        final_usage = final_response.usage


    else:
        # No tool used; direct reply
        assistant_reply = msg.content
        final_usage = usage_info  # reuse first response usage


    # --- Log final assistant reply ---
    convo_df = pd.concat([
        convo_df,
        pd.DataFrame([{
            "user": user_input,
            "assistant": assistant_reply,
            "embedding": get_conversation_embedding(f"User: {user_input}\nAssistant: {assistant_reply}"),
            "prompt_tokens": final_usage.prompt_tokens,
            "completion_tokens": final_usage.completion_tokens,
            "total_tokens": final_usage.total_tokens
        }])
    ], ignore_index=True)


    return assistant_reply, convo_df




# import pandas as pd

# pkl_path = r"C:\MIS ARCHIVOS\NISR_GDL\GDL\Gender_Data_Lab\conversation_log.pkl"
# conversation_log = pd.read_pickle(pkl_path)

# conversation_log = conversation_log[["user", "assistant", "total_tokens"]]

# csv_path = r"C:\Users\user\Downloads\GDL_CHATBOT_EVALUATION\conversation_log.csv"
# conversation_log.to_csv(csv_path, index=False)
# print(f"Dataset saved to {csv_path}")