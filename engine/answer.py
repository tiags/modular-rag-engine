"""Answer a question from a library, citing the passages used."""

import ollama
import sys
import tomllib
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from engine.search import hybrid_search, rank_documents_by_all_passages
from engine.check import check_answer
from engine.trust import trust_score


PASSAGES_TO_SEARCH = 200
PASSAGES_COUNTED_PER_CASE = 5
ANSWER_MODEL = "qwen3.5:35b-a3b"

NO_SOURCES_MESSAGE = (
    "The library doesn't contain documents relevant to this question. "
    "Try rephrasing it, or ask about a topic the library covers."
)


def find_sources(question_text, library_name, model_name, number_of_cases=5, passages_shown_per_case=2):
    """Return the best cases for a question, each with its best passages."""
    results = hybrid_search(question_text, library_name, PASSAGES_TO_SEARCH, model_name)
    ranked_citations = rank_documents_by_all_passages(results, PASSAGES_COUNTED_PER_CASE)

    sources = []
    for citation in ranked_citations[:number_of_cases]:
        case_passages = [result for result in results if result["citation"] == citation]
        sources.extend(case_passages[:passages_shown_per_case])
    best_similarity = max(
        (result["similarity"] for result in results if result.get("similarity") is not None),
        default=0.0,
    )
    return sources, best_similarity

def format_sources(sources):
    """Number each passage, with its citation and paragraphs as a header."""
    formatted_sources = []
    for number, source in enumerate(sources, start=1):
        header = source["citation"]
        first_paragraph = source["paragraph_number"]
        last_paragraph = source["last_paragraph_number"]
        if first_paragraph and last_paragraph and last_paragraph != first_paragraph:
            header += f", paras {first_paragraph}–{last_paragraph}"
        elif first_paragraph:
            header += f", para {first_paragraph}"
        formatted_sources.append(f"Source {number} ({header})\n{source['text']}")
    return "\n\n".join(formatted_sources)


def build_prompt(question_text, sources, library_name):
    """Fill the library's prompt with the question and its sources."""
    with open(f"libraries/{library_name}/prompt.txt") as prompt_file:
        prompt_template = prompt_file.read()
    return prompt_template.format(sources=format_sources(sources), question=question_text)

def generate_with_ollama(prompt, answer_model):
    """Send the prompt to a local model through Ollama and return its answer."""
    response = ollama.chat(
        model=answer_model,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0.2, "num_ctx": 16384},
        think=False,
    )
    return response["message"]["content"]

def generate_with_gemini(prompt, answer_model):
    """Send the prompt to a Gemini model through Google's API and return its answer."""
    load_dotenv()
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = client.models.generate_content(
        model=answer_model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.2),
    )
    return response.text


def generate_answer(prompt, answer_settings):
    """Send the prompt to the answer model named in the library's settings."""
    if answer_settings["provider"] == "gemini":
        return generate_with_gemini(prompt, answer_settings["model"])
    return generate_with_ollama(prompt, answer_settings["model"])

def answer_question(question_text, library_name):
    """Answer a question from a library, with its sources and trust score."""
    with open(f"libraries/{library_name}/settings.toml", "rb") as settings_file:
        library_settings = tomllib.load(settings_file)

    sources, best_similarity = find_sources(
        question_text, library_name, library_settings["search"]["embedding_model"]
    )
    if best_similarity < library_settings["trust"]["no_sources_threshold"]:
        return {
            "question": question_text,
            "answer": NO_SOURCES_MESSAGE,
            "trust": trust_score(best_similarity, [], library_settings["trust"]),
            "checks": [],
            "sources": [],
        }
    answer_text = generate_answer(build_prompt(question_text, sources, library_name), library_settings["answer"])
    checks = check_answer(answer_text, sources)
    trust = trust_score(best_similarity, checks, library_settings["trust"])
    return {
        "question": question_text,
        "answer": answer_text,
        "trust": trust,
        "checks": checks,
        "sources": sources,
    }

if __name__ == "__main__":
    result = answer_question(sys.argv[2], sys.argv[1])
    print(result["answer"])

    trust = result["trust"]
    print(
        f"\nTrust: {trust['score']}/100 · {trust['source_label']} sources · "
        f"{trust['verified_count']} of {trust['quote_count']} quotes verified"
    )
    for check in result["checks"]:
        if check["result"] != "verified":
            print(f"  ✗ {check['result']}: {check['citation_text']}")

    print("\nSources:")
    for source in result["sources"]:
        paragraph = f", para {source['paragraph_number']}" if source["paragraph_number"] else ""
        print(f"\n{source['citation']}{paragraph}")
        print(source["text"][:300])