import json
import os
from datetime import datetime
from docx import Document

# ==========================
# CONFIGURAÇÕES BÁSICAS
# ==========================
PERFIL_PATH = "perfil.json"
VAGA_PATH = "vaga.txt"
OUTPUT_DOCX = "Curriculo_ATS.docx"

# Coloque sua chave de API da OpenAI como variável de ambiente: OPENAI_API_KEY
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# ==========================
# FUNÇÕES DE DADOS
# ==========================

def carregar_perfil():
    with open(PERFIL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def carregar_vaga():
    try:
        with open(VAGA_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


# ==========================
# MATCH LOCAL (FUNCIONA OFFLINE)
# ==========================

def extrair_keywords_local(vaga_texto, habilidades):
    vaga_lower = vaga_texto.lower()
    relevantes = [h for h in habilidades if h.lower() in vaga_lower]
    return relevantes if relevantes else habilidades


# ==========================
# IA (OPCIONAL – MODO HÍBRIDO)
# ==========================

def gerar_resumo_com_ia(perfil, vaga_texto, habilidades_match):
    """
    Se existir chave de API, usa IA para gerar resumo otimizado.
    Caso contrário, usa resumo local simples.
    """

    if not OPENAI_API_KEY:
        return montar_resumo_local(perfil["resumo_base"], habilidades_match)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)

        prompt = f"""
        Crie um resumo profissional curto, otimizado para ATS.

        Perfil do candidato:
        {json.dumps(perfil, ensure_ascii=False, indent=2)}

        Descrição da vaga:
        {vaga_texto}

        Regras:
        - Máximo 4 linhas
        - Linguagem profissional
        - Incluir palavras-chave relevantes da vaga
        - Não inventar experiências
        """

        resposta = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
        )

        return resposta.choices[0].message.content.strip()

    except Exception:
        return montar_resumo_local(perfil["resumo_base"], habilidades_match)


# ==========================
# RESUMO LOCAL (FALLBACK)
# ==========================

def montar_resumo_local(resumo_base, keywords_match):
    if not keywords_match:
        return resumo_base

    extras = ", ".join(keywords_match[:5])

    return (
        f"{resumo_base} Possui conhecimentos em {extras}, "
        f"com foco em desenvolvimento contínuo e aplicação prática em ambientes corporativos."
    )


# ==========================
# GERAÇÃO DOCX
# ==========================

def gerar_docx(perfil, resumo_final, habilidades_final):
    doc = Document()

    doc.add_heading(perfil["nome"], level=1)
    doc.add_paragraph(perfil["cargo_base"])
    doc.add_paragraph(f"Gerado em: {datetime.now().strftime('%d/%m/%Y')}")

    doc.add_heading("Resumo Profissional", level=2)
    doc.add_paragraph(resumo_final)

    doc.add_heading("Habilidades", level=2)
    for h in habilidades_final:
        doc.add_paragraph(h, style="List Bullet")

    doc.add_heading("Experiência Profissional", level=2)
    for exp in perfil["experiencias"]:
        doc.add_paragraph(f"{exp['cargo']} — {exp['empresa']}", style="List Bullet")
        doc.add_paragraph(exp["descricao"])

    doc.add_heading("Educação", level=2)
    doc.add_paragraph(perfil["educacao"])

    doc.save(OUTPUT_DOCX)


# ==========================
# EXECUÇÃO PRINCIPAL
# ==========================

def main():
    print("=== GERADOR DE CURRÍCULO ATS (HÍBRIDO) ===\n")

    perfil = carregar_perfil()
    vaga_texto = carregar_vaga()

    habilidades_match = extrair_keywords_local(vaga_texto, perfil["habilidades"])

    resumo_final = gerar_resumo_com_ia(perfil, vaga_texto, habilidades_match)

    gerar_docx(perfil, resumo_final, habilidades_match)

    print(f"Currículo gerado com sucesso: {OUTPUT_DOCX}")


if __name__ == "__main__":
    main()
