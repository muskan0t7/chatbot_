import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------
# Intent Mapping
# ---------------------------------------

INTENT_MAP = {
    "about": [
        "about",
        "company",
        "who are you",
        "business",
        "organization",
        "what does your company do",
        "what do you do",
        "services",
        "phoenix",
        "phoenix technologies",
        "phoenix digital technologies",
        "what is phoenix",
        "what is phoenix technologies",
        "what is phoenix digital technologies"
    ],
    "contact": [
        "contact",
        "address",
        "office",
        "location",
        "where",
        "phone",
        "number",
        "email"
    ],

    "cloud": [
        "cloud",
        "aws",
        "azure",
        "gcp",
        "oracle cloud",
        "oci"
    ],

    "migration": [
        "migration",
        "cloud migration",
        "migrate"
    ],

    "security": [
        "security",
        "cyber",
        "risk",
        "compliance"
    ],

    "automation": [
        "automation",
        "hyper automation",
        "workflow",
        "rpa"
    ],

    "aiml": [
        "ai",
        "ml",
        "machine learning",
        "artificial intelligence",
        "generative ai"
    ]
}

COMPANY_INFO = {

    "company": "Phoenix Digital Technologies",

    "website": "https://phoenixdigitaltechnologies.com",

    "email": "enquiry@phoenixdigitaltech.net",

    "offices": {

        "uae": {
            "country": "United Arab Emirates",
            "city": "Dubai",
            "address": "...",
            "phone": "+971 4 262 3107"
        },

        "india": {
            "country": "India",
            "city": "India",
            "address": "...",
            "phone": "+91 98 4554 0864"
        },

        "usa": {
            "country": "United States",
            "city": "USA",
            "address": "...",
            "phone": "+1 (302) 384-9849"
        }
    }
}

# ---------------------------------------
# Detect Intent
# ---------------------------------------

def detect_intent(question):

    question = question.lower()

    for intent, keywords in INTENT_MAP.items():

        for keyword in keywords:

            if keyword in question:
                return intent

    return None


# ---------------------------------------
# Load Website Data
# ---------------------------------------

def load_data():

    with open("website_data.json", "r", encoding="utf-8") as file:
        return json.load(file)


pages = load_data()

documents = [page["content"] for page in pages]

vectorizer = TfidfVectorizer(stop_words="english")

tfidf_matrix = vectorizer.fit_transform(documents)


# ---------------------------------------
# Extract Relevant Answer
# ---------------------------------------

def get_relevant_answer(question, content):

    ignore_words = [
        "copyright",
        "©",
        "all rights reserved",
        "our partners",
        "projects delivered",
        "global reach",
        "client satisfaction",
        "industries served",
        "security technologies",
        "cloud platforms",
        "ai & ml frameworks",
        "ready to transform",
        "test",
        "contact us today",
        "thank you"
    ]

    question_lower = question.lower()

    # ----------------------------
    # Phone Number
    # ----------------------------

    if any(word in question_lower for word in ["phone", "number", "contact number"]):
        phones = []
        for line in content.splitlines():
            line = line.strip()
            if "+" in line or any(char.isdigit() for char in line):
                phones.append(line)
        phones = [phone for phone in phones if phone]
        if phones:
            return "".join(phones)

    # ----------------------------
    # Email
    # ----------------------------

    if any(word in question_lower for word in [
        "email",
        "mail",
        "e-mail",
        "contact email"
    ]):
        return f"Email: {COMPANY_INFO['email']}"

    # ----------------------------
    # Website
    # ----------------------------

    if any(word in question_lower for word in [
        "website",
        "official website",
        "site"
    ]):
        return f"Official Website: {COMPANY_INFO['website']}"

    # ----------------------------
    # Founder / CEO / Owner
    # ----------------------------

    if any(word in question_lower for word in [
        "founder",
        "owner",
        "ceo",
        "managing director",
        "director"
    ]):
        return (
            "I couldn't find information about the founder, "
            "CEO or owner on the available Phoenix Digital "
            "Technologies website."
        )

    # ----------------------------
    # Headquarters
    # ----------------------------

    if any(word in question_lower for word in [
        "headquarters",
        "head office",
        "headquarter"
    ]):
        return (
            "Phoenix Digital Technologies is headquartered "
            "in Dubai, United Arab Emirates."
        )

    # ----------------------------
    # Office Locations
    # ----------------------------

    if any(word in question_lower for word in [
        "address",
        "location",
        "office",
        "located",
        "head office"
    ]):
        if "india" in question_lower:
            office = COMPANY_INFO["offices"]["india"]
            return f"""India Office

Address:
{office["address"]}

Phone:
{office["phone"]}"""
        elif any(word in question_lower for word in ["usa", "united states", "america"]):
            office = COMPANY_INFO["offices"]["usa"]
            return f"""USA Office

Address:
{office["address"]}

Phone:
{office["phone"]}"""
        elif any(word in question_lower for word in ["uae", "dubai", "united arab emirates"]):
            office = COMPANY_INFO["offices"]["uae"]
            return f"""Dubai Office

Address:
{office["address"]}

Phone:
{office["phone"]}"""
        else:
            return f"""Phoenix Digital Technologies has offices in:

🇦🇪 Dubai, UAE

🇮🇳 India

🇺🇸 United States

Ask me if you want the address of a specific office."""

    # ----------------------------
    # Clean Lines
    # ----------------------------

    sentences = []
    for line in content.splitlines():
        line = line.strip()
        if len(line) < 25:
            continue
        if any(word in line.lower() for word in ignore_words):
            continue
        sentences.append(line)

    if len(sentences) <= 3:
        return "".join(sentences)

    local_vectorizer = TfidfVectorizer(stop_words="english")
    vectors = local_vectorizer.fit_transform(sentences + [question])
    # Use row/column slicing to get sparse matrix rows (avoids __getitem__ on spmatrix)
    question_vector = vectors[-1, :]
    sentence_vectors = vectors[:-1, :]  # type: ignore

    similarity = cosine_similarity(
        question_vector,
        sentence_vectors
    ).flatten()

    best_indexes = similarity.argsort()[-3:][::-1]
    answer = []
    for index in best_indexes:
        if similarity[index] > 0:
            answer.append(sentences[index])
    if answer:
        return "\n".join(answer)
    return sentences[0]
# ---------------------------------------
# Get Page by URL Keyword
# ---------------------------------------

def get_page_by_keyword(keyword, question):

    keyword = keyword.lower()

    for page in pages:

        if keyword in page["url"].lower():

            return {
                "title": "Phoenix Digital Technologies",
                "content": get_relevant_answer(
                    question,
                    page["content"]
                )
            }

    return None


# ---------------------------------------
# Search Answer
# ---------------------------------------

def search_answer(question):
    question = question.lower().strip()

    # Greetings
    if question in ["hi", "hello", "hey"]:
        return {
            "title": "Phoenix Digital Technologies",
            "content": "Hello! Welcome to Phoenix Digital Technologies. How can I help you today?"
        }

    # Thanks
    if question in ["thanks", "thank you", "thankyou", "thanl you"]:
        return {
            "title": "Phoenix Digital Technologies",
            "content": "You're welcome! If you have any more questions about Phoenix Digital Technologies, feel free to ask."
        }

    # Goodbye
    if question in ["bye", "goodbye", "see you", "exit"]:
        return {
            "title": "Phoenix Digital Technologies",
            "content": "Thank you for visiting Phoenix Digital Technologies. Have a great day!"
        }

    intent = detect_intent(question)

    # Intent -> URL keyword mapping
    intent_urls = {
        "about": "who-we-are",
        "contact": "contact-us",
        "cloud": "cloud-service",
        "migration": "cloud-migration",
        "security": "next-gen-security",
        "automation": "hyper-automation",
        "aiml": "/aiml"
    }

    # ----------------------------
    # Intent Routing
    # ----------------------------

    if intent:
        page = get_page_by_keyword(
            intent_urls.get(intent, ""),
            question
        )

        if page:
            return page

    # ----------------------------
    # TF-IDF Search
    # ----------------------------

    question_vector = vectorizer.transform([question])

    similarity = cosine_similarity(
        question_vector,
        tfidf_matrix
    ).flatten()

    best_score = similarity.max()

    # No relevant information
    if best_score < 0.35:

        return {

            "title": "No Information Found",

            "content":
            "Sorry, I couldn't find relevant information about that on the Phoenix Digital Technologies website."
        }

    best_index = similarity.argmax()
    question_words = question.lower().split()

    matched = False

    for page in pages:
        content = page["content"].lower()

        for word in question_words:
            if len(word) > 3 and word in content:
                matched = True
                break

        if matched:
            break

    if not matched:
        return {
            "title": "No Information Found",
            "content": "Sorry, I couldn't find relevant information about that on the Phoenix Digital Technologies website."
        }

    page = pages[best_index]

    return {
        "title": "Phoenix Digital Technologies",
        "content": get_relevant_answer(
            question,
            page["content"]
        )
    }

# ---------------------------------------
# Console Chatbot
# ---------------------------------------

def chatbot():

    print("=" * 65)
    print("      Phoenix Digital Technologies Chatbot")
    print("=" * 65)
    print("Ask me about:")
    print("• Company")
    print("• Cloud Services")
    print("• AI / ML")
    print("• Cyber Security")
    print("• Hyper Automation")
    print("• Contact Details")
    print("\nType 'exit' to quit.\n")

    while True:

        question = input("You : ").strip()

        if not question:
            print("\nPlease enter a question.\n")
            continue

        if question.lower() in ["exit", "quit"]:

            print("\nThank you for using Phoenix Digital Technologies Chatbot!")
            print("Have a great day!\n")
            break

        result = search_answer(question)

        print("\n" + "=" * 65)
        print("Title :", result["title"])
        print("-" * 65)
        print(result["content"])
        print("=" * 65 + "\n")


# ---------------------------------------
# Main
# ---------------------------------------

if __name__ == "__main__":
    chatbot()
