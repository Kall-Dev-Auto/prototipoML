import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
import time
from datetime import datetime

from login_apiecomm import fazer_login
from salvar_com_validacao import salvar_com_validacao
from preenche_categorias import preencher_categoria
from preenche_categorias_marketplace import preencher_categorias_marketplace

# === CONFIGURAÇÃO DO NAVEGADOR ===
options = Options()
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

# === LOGIN ===
fazer_login(driver, wait)

# === LOG DE EXECUÇÃO ===
log_path = "log_categoria_ml.txt"
with open(log_path, "a", encoding="utf-8") as log:
    log.write(f"\n=== Execução: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")

# === LER EXCEL COM PRODUTOS ===
df = pd.read_excel("categorias_mapeadas.xlsx")

for _, produto in df.iterrows():
    try:
        produto_id = str(produto["ID Produto"])
        categoria_str = produto["Categoria Sugerida"]

        print(f"\n📦 Acessando produto: {produto_id}")
        url = f"https://app.apiecomm.com.br/Portal/Portal.php/HUB-Produtos/{produto_id}"
        driver.get(url)

        # === CATEGORIA GLOBAL ===
        sucesso_global = preencher_categoria(driver, wait, produto_id, categoria_str, log_path, canal_id="0")
        if not sucesso_global:
            continue

        # Salvar página após categoria global
        try:
            salvar_com_validacao(driver, wait, produto_id, log_path)
        except:
            continue

        # === CATEGORIAS MARKETPLACE ===
        sucesso_marketplace = preencher_categorias_marketplace(
            driver, wait, produto_id, categoria_str, log_path, excecoes=[]
        )
        if not sucesso_marketplace:
            continue

        # Salvar página final após canais de venda
        try:
            salvar_com_validacao(driver, wait, produto_id, log_path)
        except:
            continue

        print(f"✅ Produto {produto_id} finalizado com sucesso.")
        time.sleep(2)

    except Exception as e:
        print(f"⚠️ Erro ao processar linha: {e}")
        continue

print("🌟 Fim do processo.")
driver.quit()
