import argparse
import json
import os
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lancamentos.json")


def load_entries() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_entries(entries: list[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(entries, file, ensure_ascii=False, indent=2)


def add_entry(entry_type: str, amount: float, category: str, description: str) -> None:
    if amount <= 0:
        raise ValueError("O valor deve ser maior que zero.")

    entries = load_entries()
    entry = {
        "id": (entries[-1]["id"] + 1) if entries else 1,
        "type": entry_type,
        "amount": round(amount, 2),
        "category": category.strip().lower(),
        "description": description.strip(),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    entries.append(entry)
    save_entries(entries)
    print(f"Lançamento #{entry['id']} registrado ({entry_type}: R$ {entry['amount']:.2f}).")


def show_summary() -> None:
    entries = load_entries()
    income = sum(e["amount"] for e in entries if e["type"] == "entrada")
    expense = sum(e["amount"] for e in entries if e["type"] == "saida")
    balance = income - expense

    print("=== Resumo Financeiro ===")
    print(f"Entradas: R$ {income:.2f}")
    print(f"Saídas:   R$ {expense:.2f}")
    print(f"Saldo:    R$ {balance:.2f}")


def list_entries(entry_type: str | None = None) -> None:
    entries = load_entries()
    if entry_type:
        entries = [e for e in entries if e["type"] == entry_type]

    if not entries:
        print("Nenhum lançamento encontrado.")
        return

    for e in entries:
        sign = "+" if e["type"] == "entrada" else "-"
        desc = f" — {e['description']}" if e["description"] else ""
        print(f"[{e['id']}] {e['date']} | {sign}R$ {e['amount']:.2f} | {e['category']}{desc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Controle financeiro pessoal via linha de comando.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Adiciona uma entrada ou saída")
    add_parser.add_argument("tipo", choices=["entrada", "saida"], help="Tipo do lançamento")
    add_parser.add_argument("valor", type=float, help="Valor em reais")
    add_parser.add_argument("--categoria", default="geral", help="Categoria do lançamento")
    add_parser.add_argument("--descricao", default="", help="Descrição opcional")

    subparsers.add_parser("resumo", help="Exibe entradas, saídas e saldo atual")

    list_parser = subparsers.add_parser("listar", help="Lista lançamentos")
    list_parser.add_argument("--tipo", choices=["entrada", "saida"], help="Filtra por tipo")

    args = parser.parse_args()

    try:
        if args.command == "add":
            add_entry(args.tipo, args.valor, args.categoria, args.descricao)
        elif args.command == "resumo":
            show_summary()
        elif args.command == "listar":
            list_entries(args.tipo)
    except ValueError as err:
        print(f"Erro: {err}")


if __name__ == "__main__":
    main()
