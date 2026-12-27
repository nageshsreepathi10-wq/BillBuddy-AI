import os

import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="BillBuddy AI", page_icon="⚡", layout="wide")

st.markdown(
    """
    <style>
    .stApp {background: linear-gradient(135deg, #eef7ff, #f7f0ff);}
    .main-title {font-size: 42px; font-weight: 800; color: #174ea6; text-align: center;}
    .subtitle {text-align: center; color: #555; font-size: 18px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="main-title">⚡ BillBuddy AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Understand your electricity bill easily</div>',
    unsafe_allow_html=True,
)
st.write("")

st.sidebar.title("⚙️ Settings")

# Load a key from environment variables or Streamlit Secrets when configured.
api_key = os.getenv("GOOGLE_API_KEY", "")
try:
    api_key = st.secrets.get("GOOGLE_API_KEY", api_key)
except Exception:
    pass

if api_key:
    st.sidebar.success("Gemini API key loaded securely.")
else:
    api_key = st.sidebar.text_input(
        "Gemini API Key",
        type="password",
        help="Used for this session only. Never commit your API key to GitHub.",
    )

language = st.sidebar.selectbox(
    "Choose explanation language",
    [
        "English", "Telugu", "Hindi", "Tamil", "Kannada",
        "Malayalam", "Marathi", "Bengali", "Gujarati"
    ],
    index=1,
)

st.sidebar.info(
    "The uploaded bill is sent to Gemini for analysis. "
    "Avoid uploading documents containing information you do not want to share."
)

st.subheader("📄 Upload your electricity bill")
uploaded_file = st.file_uploader(
    "Upload a bill in PDF or image format",
    type=["pdf", "png", "jpg", "jpeg", "webp"],
)

if uploaded_file is not None:
    st.success("Bill uploaded successfully!")
    file_type = uploaded_file.type or "application/octet-stream"

    if file_type.startswith("image/"):
        st.image(uploaded_file, caption="Uploaded electricity bill", use_container_width=True)
    elif file_type == "application/pdf":
        st.info("PDF bill uploaded. Gemini will read the document.")

    if st.button("🔍 Explain My Bill", type="primary"):
        if not api_key:
            st.error("Please enter your Gemini API key in the sidebar.")
        else:
            try:
                client = genai.Client(api_key=api_key)
                bill_part = types.Part.from_bytes(
                    data=uploaded_file.getvalue(),
                    mime_type=file_type,
                )

                prompt = f"""
You are BillBuddy AI, an assistant that explains electricity bills
in simple language. Read the uploaded bill and explain it in {language}.

Include, when available:
1. Electricity provider and bill details
2. Billing period and bill issue date
3. Previous and current meter readings
4. Units consumed
5. Fixed and energy charges
6. Electricity duty, taxes, fuel adjustment and other charges
7. Subsidies, rebates and arrears
8. Total amount and how it is calculated
9. Due date and payment information
10. Possible discrepancies to verify
11. Practical electricity-saving suggestions

Use simple words and clear headings. Extract only visible information.
Do not guess or invent missing values. If a detail is unclear, say
"Not clearly visible" or "Not readable". Keep dates, amounts and units
accurate. Do not repeat full consumer numbers, addresses, phone numbers,
or other sensitive personal information. Do not claim the provider made
an error unless the bill clearly supports that conclusion.
"""

                with st.spinner("Gemini is reading your bill..."):
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[prompt, bill_part],
                    )

                if response.text:
                    st.subheader("💡 Your Bill Explanation")
                    st.markdown(response.text)
                    st.success("Bill explanation completed!")
                    st.download_button(
                        "⬇️ Download Explanation",
                        data=response.text,
                        file_name="BillBuddy_Explanation.txt",
                        mime="text/plain",
                    )
                else:
                    st.warning("The AI did not return an explanation. Please try again.")

            except Exception as error:
                st.error(
                    "Something went wrong. Check your API key, internet connection, "
                    "file type, and Gemini model access."
                )
                st.caption(f"Technical details: {error}")
else:
    st.info("Please upload your electricity bill to get started.")

st.divider()
st.caption(
    "BillBuddy AI is an educational project. "
    "Please verify important bill details with your electricity provider."
)
