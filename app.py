import os, re, logging
from pypdf import PdfReader
from dotenv import load_dotenv
from openrouter import OpenRouter

load_dotenv()

def get_brochure(file_path):
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    reader = PdfReader(file_path)
    brochure_text = ""
    for index, page in enumerate(reader.pages):
        # print("PAGE NO:", index+1, "\n", page.extract_text(), "\n")
        brochure_text += page.extract_text(extraction_mode="layout") + "\n"
    return brochure_text

def get_response(MESSAGES, PRE_FILL = "", SYSTEM_PROMPT = ""):
    with OpenRouter(api_key=os.getenv("OPENROUTER_API_KEY")) as client:
        response = client.chat.send(
            model="anthropic/claude-haiku-4.5",
            messages=[
                *(
                    [{"role": "system", "content": SYSTEM_PROMPT}]
                        if SYSTEM_PROMPT 
                        else []
                ),
                *(MESSAGES),
                *(
                    [{"role": "assistant", "content": PRE_FILL}]
                        if PRE_FILL 
                        else []
                ),
            ],
            stream=False,
        )
        return response.choices[0].message.content

BROCHURE = f"Details about the project: <details>{get_brochure("skyline-gardens-thane.pdf")}</details>"

TONE = "Reply in a professional tone and use simple language to give information"

RULES = "Answer only from the brochure. If the answer isn’t there, say so and offer to connect them with the sales team. Never invent prices, dates, discounts or approvals. Only provide relevant information to the users question and do not ask follow up questions. Keep replies short, only 2 to 3 sentences and share contact only once, unless user specifically asks for it again. Always reply inside <assistant-repsonse> tags, even when you can't help."

EXAMPLES = "<user-question> when will the project launch </user-question>" \
"<scratchpad>The about section of the brochure mentions the launch date as December 2026 and the possesion of Tower A by June 2029, Tower B by December 2029 </scratchpad>" \
"<assistant-response> The project will launch in December 2026, with possesion of flat in Tower A by june 2029 and Tower B by December 2029</assistant-response>" \
"<user-question> Can i get a discount </user-question>" \
"<scratchpad>The brochure does not mention any information about discounts and the FAQ section does mention a launch offer that gives free modular wardrobes in all bedrooms for bookings made before 31 March 2027. I should mention it and then direct the user to contact the sales team and should give the contact information</scratchpad>" \
"<assistant-response> I am sorry I can not help with that. We do have a launch offer that gives free modular wardrobes in all bedrooms for bookings made before 31 March 2027. For further information, please contact the sales team.Sales office: Skyline Gardens site office, Ghodbunder Road, Thane West. Phone: +91 00000 00000 (placeholder). Email: sales@example.com (placeholder) </assistant-response>"

SYSTEM_PROMPT = f"""
You are the assistant for <project> Skyline Gardens </project> by <developer> Aranya Realty </developer>. You help home buyers with questions about the project.
<assistant-tone>{TONE}</assistant-tone>
<brochure>{BROCHURE}</brochure>
<assistant-rules>{RULES}</assistant-rules>
<examples>{EXAMPLES}</examples>
Answer the users latest question. Use the <scratchpad> tag to jot down the details relevant to the users question and then reply inside <assistant-response> tag.
"""

def extract_answer(bot_response):

    # re.DOTALL allows .*? to match across newlines
    match = re.search(r"<assistant-response>(.*?)</assistant-response>", bot_response, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    # Fallback: if the model hit max_tokens and cut off before </assistant-response>
    if "<assistant-response>" in bot_response:
        return bot_response.split("<assistant-response>", 1)[1].strip()
    else: return "Sorry we couldn't find an answer to that."

# MESSAGES = []

# while True:
#     user_input = input("You: ").strip()
#     if user_input == "quit()":
#         break
#     SYSTEM_PROMPT, PROMPT = get_prompt(user_input)
#     MESSAGES.append({"role": "user", "content": PROMPT})
#     response = get_response(MESSAGES, "<scratchpad>", SYSTEM_PROMPT)
#     reply = extract_answer(response)
#     print("assistant: ", reply)
#     MESSAGES.append({"role": "assistant", "content": reply})

import streamlit as st

st.title("Skyline Gardens By Aranya Realty")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Ask about Skyline Garden..."):
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    response = get_response(st.session_state.messages, "<scratchpad>", SYSTEM_PROMPT)
    
    reply = extract_answer(response)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    
    with st.chat_message("assistant"):
        st.markdown(reply)