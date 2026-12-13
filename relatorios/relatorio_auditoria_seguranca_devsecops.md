# 🛡️ Relatório de Auditoria de Segurança DevSecOps & 'Security by Design'

**Data da Emissão:** 13/12/2026 15:53:45  
**Score Geral de Segurança:** `10.0/100.0`  
**Arquivos Analisados:** `1293`  

## 1. Conformidade de Bancos de Dados & Armazenamento

| Motor / Banco | Caminho | Status | Criptografia / Proteção | Políticas |
| :--- | :--- | :---: | :--- | :--- |
| **Mongita Disk Engine (MongoDB Compatible)** | `sistema_gestao_frotas/dados/mongodb_data` | `APROVADO` | Ativa (Controle de acesso por permissão de SO e Argon2id para senhas) | Mínimo 8 caracteres, maiúscula, minúscula, números e caractere especial (rejeita puramente numéricas) |
| **SQLite 3 (sistema_seguro.db)** | `dados/sistema_seguro.db` | `APROVADO` | Modo Read-Only / Analítico Confinado | OK |
| **SQLite 3 (resultados_dissertacao.db)** | `dados/resultados_dissertacao.db` | `APROVADO` | Modo Read-Only / Analítico Confinado | OK |

## 2. Matriz de Ameaças Detectadas no Código e Sugestões de Correção

### 1. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/artigos_analise.py` (Linha 198)
- **Trecho do Código:**
```
h = hashlib.md5(p.read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 2. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/gerar_epubs.py` (Linha 150)
- **Trecho do Código:**
```
tcc_hash = hashlib.md5((ROOT / "relatorios/principais/tcc_eduardo.pdf").resolve().read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 3. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/gerar_epubs.py` (Linha 152)
- **Trecho do Código:**
```
h = hashlib.md5(p.read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 4. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/gerar_protocolo_sigma_artigos.py` (Linha 54)
- **Trecho do Código:**
```
h = hashlib.md5()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 5. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/gerar_relatorio_pbs.py` (Linha 328)
- **Trecho do Código:**
```
hashes = {hashlib.md5(p.read_bytes()).hexdigest() for p in arquivos}
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 6. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/rsl_prisma.py` (Linha 354)
- **Trecho do Código:**
```
md5 = hashlib.md5(path.read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 7. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/epub_util.py` (Linha 64)
- **Trecho do Código:**
```
h = hashlib.md5(data).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 8. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/gerar_protocolo_e_relatorio_rsl.py` (Linha 42)
- **Trecho do Código:**
```
h = hashlib.md5()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 9. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/buscar_artigos.py` (Linha 813)
- **Trecho do Código:**
```
slug += "_" + hashlib.sha1((r["doi"] or r["titulo"]).encode("utf-8")).hexdigest()[:10]
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 10. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `scripts/buscar_artigos.py` (Linha 1292)
- **Trecho do Código:**
```
md5 = lambda f: hashlib.md5(f.read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 11. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `biblio_now/biblionow/nucleo.py` (Linha 257)
- **Trecho do Código:**
```
return hashlib.md5(f.read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 12. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `biblio_now/biblionow/validacao.py` (Linha 153)
- **Trecho do Código:**
```
md5.setdefault(hashlib.md5(f.read_bytes()).hexdigest(), []).append(f.name)
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 13. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `biblio_now/biblionow/base.py` (Linha 379)
- **Trecho do Código:**
```
slug += "_" + hashlib.sha1((r["doi"] or r["titulo"]).encode("utf-8")).hexdigest()[:10]
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 14. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `biblio_now/biblionow/base.py` (Linha 821)
- **Trecho do Código:**
```
md5 = lambda f: hashlib.md5(f.read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 15. [HIGH] Manipulação Insegura do DOM (XSS em JavaScript)

- **Categoria:** `A03:2021 - Injection (XSS)`
- **Localização:** `biblio_now/biblionow/static/app.js` (Linha 277)
- **Trecho do Código:**
```
sel.innerHTML = Array.from({ length: n }, (_, i) => `<option value="${i + 1}">${i === 0 ? (n > 1 ? "OU · qualquer bloco 
```
- **Diagnóstico de Ameaça:** Inserção direta de dados dinâmicos no DOM através de 'innerHTML' sem sanitização contra XSS.
- **💡 Correção e Melhoria Recomendada:**
> Prefira 'textContent' ou 'innerText' para strings normais, ou utilize sanitizadores DOM (DOMPurify) antes de renderizar HTML dinâmico.

### 16. [HIGH] Manipulação Insegura do DOM (XSS em JavaScript)

- **Categoria:** `A03:2021 - Injection (XSS)`
- **Localização:** `biblio_now/biblionow/static/app.js` (Linha 565)
- **Trecho do Código:**
```
el.innerHTML = r.total ? cab + tab : `A pesquisa "${esc(estadoApp.pesquisa)}" ainda não tem obras. Elas aparecem aqui co
```
- **Diagnóstico de Ameaça:** Inserção direta de dados dinâmicos no DOM através de 'innerHTML' sem sanitização contra XSS.
- **💡 Correção e Melhoria Recomendada:**
> Prefira 'textContent' ou 'innerText' para strings normais, ou utilize sanitizadores DOM (DOMPurify) antes de renderizar HTML dinâmico.

### 17. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `biblio_now/scripts_originais/buscar_artigos.py` (Linha 368)
- **Trecho do Código:**
```
slug += "_" + hashlib.sha1((r["doi"] or r["titulo"]).encode("utf-8")).hexdigest()[:10]
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 18. [HIGH] Algoritmo de Hashing Fraco / Depreciado (MD5 / SHA1)

- **Categoria:** `A02:2021 - Cryptographic Failures`
- **Localização:** `biblio_now/scripts_originais/buscar_artigos.py` (Linha 779)
- **Trecho do Código:**
```
md5 = lambda f: hashlib.md5(f.read_bytes()).hexdigest()
```
- **Diagnóstico de Ameaça:** Uso de funções hash vulneráveis a colisões para fins de segurança ou senhas.
- **💡 Correção e Melhoria Recomendada:**
> Para senhas, utilize exclusivamente Argon2id ou Bcrypt com salt. Para integridade geral de arquivos, prefira SHA-256 ou SHA-512.

### 19. [MEDIUM] Exposição de Dados Pessoais Sensíveis (LGPD)

- **Categoria:** `LGPD Art. 46 / A04:2021`
- **Localização:** `cofre_senhas/cli.py` (Linha 16)
- **Trecho do Código:**
```
print("erro: senha mestra não pode ser vazia", file=sys.stderr)
```
- **Diagnóstico de Ameaça:** Registro em logs de terminal ou console contendo CPFs, senhas ou dados pessoais em texto claro.
- **💡 Correção e Melhoria Recomendada:**
> Aplique mascaramento de dados sensíveis ('***.***.***-**') antes de registrar qualquer evento em logs de auditoria.

### 20. [MEDIUM] Exposição de Dados Pessoais Sensíveis (LGPD)

- **Categoria:** `LGPD Art. 46 / A04:2021`
- **Localização:** `cofre_senhas/cli.py` (Linha 21)
- **Trecho do Código:**
```
print("erro: as senhas não coincidem", file=sys.stderr)
```
- **Diagnóstico de Ameaça:** Registro em logs de terminal ou console contendo CPFs, senhas ou dados pessoais em texto claro.
- **💡 Correção e Melhoria Recomendada:**
> Aplique mascaramento de dados sensíveis ('***.***.***-**') antes de registrar qualquer evento em logs de auditoria.

### 21. [MEDIUM] Exposição de Dados Pessoais Sensíveis (LGPD)

- **Categoria:** `LGPD Art. 46 / A04:2021`
- **Localização:** `cofre_senhas/cli.py` (Linha 111)
- **Trecho do Código:**
```
print(f"senha     : {entrada.senha}")
```
- **Diagnóstico de Ameaça:** Registro em logs de terminal ou console contendo CPFs, senhas ou dados pessoais em texto claro.
- **💡 Correção e Melhoria Recomendada:**
> Aplique mascaramento de dados sensíveis ('***.***.***-**') antes de registrar qualquer evento em logs de auditoria.

### 22. [MEDIUM] Exposição de Dados Pessoais Sensíveis (LGPD)

- **Categoria:** `LGPD Art. 46 / A04:2021`
- **Localização:** `cofre_senhas/cli.py` (Linha 155)
- **Trecho do Código:**
```
print("erro: informe ao menos um campo para alterar (--site/--usuario/--senha/--nota)", file=sys.stderr)
```
- **Diagnóstico de Ameaça:** Registro em logs de terminal ou console contendo CPFs, senhas ou dados pessoais em texto claro.
- **💡 Correção e Melhoria Recomendada:**
> Aplique mascaramento de dados sensíveis ('***.***.***-**') antes de registrar qualquer evento em logs de auditoria.

### 23. [MEDIUM] Exposição de Dados Pessoais Sensíveis (LGPD)

- **Categoria:** `LGPD Art. 46 / A04:2021`
- **Localização:** `cofre_senhas/cli.py` (Linha 195)
- **Trecho do Código:**
```
print(f"erro: senha mestra atual incorreta ({exc})", file=sys.stderr)
```
- **Diagnóstico de Ameaça:** Registro em logs de terminal ou console contendo CPFs, senhas ou dados pessoais em texto claro.
- **💡 Correção e Melhoria Recomendada:**
> Aplique mascaramento de dados sensíveis ('***.***.***-**') antes de registrar qualquer evento em logs de auditoria.

### 24. [MEDIUM] Exposição de Dados Pessoais Sensíveis (LGPD)

- **Categoria:** `LGPD Art. 46 / A04:2021`
- **Localização:** `cofre_senhas/cli.py` (Linha 199)
- **Trecho do Código:**
```
print("senha mestra alterada com sucesso")
```
- **Diagnóstico de Ameaça:** Registro em logs de terminal ou console contendo CPFs, senhas ou dados pessoais em texto claro.
- **💡 Correção e Melhoria Recomendada:**
> Aplique mascaramento de dados sensíveis ('***.***.***-**') antes de registrar qualquer evento em logs de auditoria.


## 3. Práticas de Segurança em Vigor no Sistema (FROTAGOV)

1. **Política de Senhas Fortes:** Validação dupla (Frontend & Backend Pydantic v2) exigindo no mínimo 8 caracteres com letras maiúsculas, minúsculas, números e caracteres especiais (proibição absoluta de senhas puramente numéricas).
2. **Identificação por CPF:** Normalização e validação de formato e unicidade no banco de dados.
3. **Hashing Criptográfico:** Credenciais processadas com algoritmos resistentes a ataques de força bruta (Argon2id/Bcrypt).
4. **RBAC Granular:** Controle de acesso baseado em 5 papéis funcionais (`ADMIN`, `GESTOR_FROTA`, `OPERADOR`, `MOTORISTA`, `AUDITOR`).

## 4. Auditoria de Bibliotecas, Patches e Atualizações de Segurança (SCA)

| Biblioteca | Versão Instalada | Papel no Sistema | Status de Segurança |
| :--- | :---: | :--- | :---: |
| **`fastapi`** | `0.143.0` | Framework Web & Roteamento REST | `ATUALIZADO (SEGURO)` |
| **`starlette`** | `1.8.0` | Núcleo ASGI & Middleware | `ATUALIZADO (SEGURO)` |
| **`uvicorn`** | `0.54.0` | Servidor ASGI de Produção | `ATUALIZADO (SEGURO)` |
| **`pydantic`** | `2.14.1` | Validação de Schemas e Contratos de Dados | `ATUALIZADO (SEGURO)` |
| **`cryptography`** | `48.0.1` | Criptografia Simétrica AES-256-GCM e AEAD | `ATUALIZADO (SEGURO)` |
| **`argon2-cffi`** | `25.1.0` | Hashing de Senhas (Argon2id - Padrão Ouro) | `ATUALIZADO (SEGURO)` |
| **`bcrypt`** | `5.0.0` | Hashing Secundário com Salt | `ATUALIZADO (SEGURO)` |
| **`pyjwt`** | `2.15.1` | Emissão e Validação de Tokens JWT | `ATUALIZADO (SEGURO)` |
| **`httpx`** | `0.28.1` | Cliente HTTP Assíncrono para Telemetria | `ATUALIZADO (SEGURO)` |
| **`pymongo`** | `4.19.0` | Driver de Banco de Dados NoSQL | `ATUALIZADO (SEGURO)` |
| **`weasyprint`** | `70.0` | Motor de Compilação Segura de Relatórios PDF | `ATUALIZADO (SEGURO)` |
