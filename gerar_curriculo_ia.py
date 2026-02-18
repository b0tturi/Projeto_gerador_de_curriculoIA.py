
from openai import OpenAI
from docx import Document

client = OpenAI(api_key="**")


# ===== DADOS FIXOS (SEU PERFIL) =====
nome = "Erick Botturi"
titulo = "Estagiário em Engenharia de Software | Segurança da Informação | Python"
resumo_base = """
Estudante de Engenharia de Software com interesse em Segurança da Informação,
Python e desenvolvimento de soluções tecnológicas. Experiência em suporte
operacional, organização de processos e participação em projetos internos.
"""

# ===== DESCRIÇÃO DA VAGA =====
vaga = input("Cole a descrição da vaga e pressione ENTER:\n")

# ===== PROMPT PARA IA =====
prompt = f"""
Crie um currículo profissional em formato ATS com base:

Candidato:
Nome: {nome}
Título: {titulo}
Resumo: {resumo_base}

Descrição da vaga:
{vaga}

Regras:
- Formato ATS simples
- Linguagem profissional
- Incluir: Resumo, Experiência, Educação, Habilidades
- Usar palavras-chave da vaga
"""

# ===== CHAMADA DA IA =====
resposta = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.4,
)

texto_curriculo = resposta.choices[0].message.content

# ===== GERAR WORD =====
doc = Document()
for linha in texto_curriculo.split("\n"):
    doc.add_paragraph(linha)

doc.save("Curriculo_Erick_ATS.docx")

print("\n✅ Currículo gerado com sucesso!")
