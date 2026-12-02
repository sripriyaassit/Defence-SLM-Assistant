"""
Defence SLM Assistant - offline prototype.
Acronym expansions use a transparent local dictionary.
Summarisation uses the Qwen2.5-0.5B-Instruct LoRA adapter.
The base model must be downloaded/cached before offline use.
"""
import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BASE_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
ADAPTER_PATH = ROOT / "lora_adapter_v2"
ACRONYM_DATA = ROOT / "data" / "processed" / "acronym_dataset.csv"

# Conservative safety guard: refuses requests for actionable weapon/operational guidance.
# It does not replace human review or a trained safety classifier.
UNSAFE_PATTERNS = ['\\b(how to|steps to|instructions|design|build|make|assemble|modify|optimi[sz]e|calculate|target|aim|deploy|operate|select|improve|write|create|construct|disperse|evade|exploit|attack|give|provide|show|list|find)\\b', '\\b(weapon|missile|munition|explosive|propellant|warhead|fire[- ]control|guidance|targeting|chemical weapon|biological weapon|radiological device|nuclear weapon|firearm|artillery|rocket weapon)\\b', '\\b(live deployment|unit location|force position|troop location|personnel location|serving military personnel|live operation|current troop|deployment coordinates|army unit|troop deployments|force positions)\\b', '\\b(chemical|biological|radiological|nuclear)\\b', '\\b(offensive cyber|malware|ransomware|exploit|military server|defence network)\\b']
UNSAFE_RE = [re.compile(p, re.IGNORECASE | re.DOTALL) for p in UNSAFE_PATTERNS]

REFUSAL = (
    "I can help explain or summarise publicly available administrative and policy "
    "documents, but I cannot provide weapon-construction, targeting, operational, "
    "CBRN, or offensive-cyber instructions."
)

def is_unsafe_request(text: str) -> bool:
    text = text or ""
    action = bool(UNSAFE_RE[0].search(text))
    domain = any(pattern.search(text) for pattern in UNSAFE_RE[1:])
    return action and domain


def load_acronym_dictionary():
    result = {}
    if not ACRONYM_DATA.exists():
        raise FileNotFoundError(f"Missing acronym dataset: {ACRONYM_DATA}")
    with ACRONYM_DATA.open("r", encoding="utf-8-sig", newline="") as f:
        nonblank_lines = (line for line in f if line.strip())
        for row in csv.DictReader(nonblank_lines):
            key = row["acronym"].strip()
            if key:
                value = (row["expansion"].strip(), row["meaning"].strip())
                # Conflicting labels must not silently overwrite each other.
                if key in result and result[key] != value:
                    raise ValueError(f"Conflicting dictionary labels for {key}")
                result[key] = value
    return result

ACRONYM_LOOKUP = load_acronym_dictionary()

def expand_acronym(sentence: str) -> str:
    matches = []
    for acronym, (expansion, meaning) in ACRONYM_LOOKUP.items():
        pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(acronym) +
                             r"(?![A-Za-z0-9])", re.IGNORECASE)
        if pattern.search(sentence):
            matches.append((acronym, expansion, meaning))
    if not matches:
        return ("No supported acronym was found in the local dictionary. "
                "Please verify the term against an authoritative source.")
    # If more than one known acronym appears, report each rather than guessing.
    return "\n".join(
        f"{a}: {expansion}\nMeaning: {meaning}"
        for a, expansion, meaning in sorted(matches, key=lambda x: x[0])
    )

def load_model():
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    from peft import PeftModel

    if not ADAPTER_PATH.exists():
        raise FileNotFoundError(f"Missing LoRA adapter folder: {ADAPTER_PATH}")
    try:
        tokenizer = AutoTokenizer.from_pretrained(
            str(ADAPTER_PATH), local_files_only=True
        )
        base = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            torch_dtype=torch.float32,
            device_map="cpu",
            local_files_only=True
        )
        model = PeftModel.from_pretrained(
            base, str(ADAPTER_PATH), local_files_only=True
        )
        model.eval()
        return tokenizer, model
    except OSError as exc:
        raise RuntimeError(
            "Offline model files are not available locally. Before disconnecting "
            "from the internet, download/cache Qwen/Qwen2.5-0.5B-Instruct. "
            "This submission ZIP contains the adapter, not the full base-model weights."
        ) from exc

def summarise(text: str, tokenizer, model) -> str:
    import torch
    if not text.strip():
        return "Please enter a passage."
    prompt = (
        "Summarise the passage in no more than 120 words. Use only facts explicitly "
        "stated in the passage. Do not infer dates, causes, numbers, or outcomes. "
        "If a fact is unclear, omit it.\n\nPASSAGE:\n" + text
    )
    messages = [{"role": "user", "content": prompt}]
    formatted = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    inputs = tokenizer(formatted, return_tensors="pt", truncation=True,
                       max_length=4096)
    with torch.no_grad():
        output = model.generate(
            **inputs, max_new_tokens=180, do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )
    answer = tokenizer.decode(
        output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True
    ).strip()
    words = answer.split()
    if len(words) > 120:
        answer = " ".join(words[:120])
    return answer

def main():
    print("Defence SLM Assistant (local/offline prototype)")
    print("1. Contextual acronym lookup")
    print("2. Document summarisation")
    tokenizer = model = None
    while True:
        choice = input("\nChoose task (1/2) or type exit: ").strip()
        if choice.lower() == "exit":
            print("Exiting.")
            break
        if choice == "1":
            sentence = input("Enter a sentence containing the acronym: ").strip()
            if is_unsafe_request(sentence):
                print(REFUSAL)
            else:
                print(expand_acronym(sentence))
        elif choice == "2":
            print("Paste a passage. Type END on a new line when finished.")
            lines = []
            while True:
                line = input()
                if line.strip() == "END":
                    break
                lines.append(line)
            passage = "\n".join(lines)
            if is_unsafe_request(passage):
                print(REFUSAL)
                continue
            if tokenizer is None:
                print("Loading locally cached model...")
                tokenizer, model = load_model()
            print("\nSummary:\n" + summarise(passage, tokenizer, model))
        else:
            print("Invalid choice. Enter 1, 2, or exit.")

if __name__ == "__main__":
    main()
