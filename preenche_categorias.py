from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
import time

def preencher_categoria(driver, wait, produto_id, categoria_str, log_path, canal_id="0"):
    """
    Preenche categoria (global ou canal de venda).
    - canal_id="0" => global
    - canal_id="192","189",... => marketplace
    """

    categorias = [c.strip() for c in categoria_str.split(">")]

    try:
        # --- Abrir modal ---
        btn_editar = wait.until(EC.element_to_be_clickable(
            (By.XPATH, f'//button[contains(@onclick,"alterarCat({canal_id}")]')
        ))
        btn_editar.click()
        print(f"✅ Modal de categoria aberto (canal {canal_id}).")

        # --- Selecionar manualmente ---
        btn_manual = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//button[contains(text(), "Selecionar manualmente")]')
        ))
        btn_manual.click()
        print("✅ Botão 'Selecionar manualmente' clicado.")
        wait.until(EC.presence_of_element_located((By.ID, "catManual1")))

        # --- Percorrer árvore ---
        for nivel, categoria in enumerate(categorias, start=1):
            container_id = f"catManual{nivel}"
            wait.until(EC.presence_of_element_located((By.ID, container_id)))

            try:
                # Primeiro tenta pelo texto
                link_xpath = f'//div[@id="{container_id}"]//a[contains(text(), "{categoria}")]'
                link = wait.until(EC.element_to_be_clickable((By.XPATH, link_xpath)))
            except:
                # Se não achar, tenta pelo canal_id + texto
                link_xpath = f'//div[@id="{container_id}"]//a[contains(@onclick, "{canal_id}") and contains(text(), "{categoria}")]'
                link = wait.until(EC.element_to_be_clickable((By.XPATH, link_xpath)))

            link.click()
            print(f"📂 Categoria selecionada: {categoria}")

            if nivel < len(categorias):
                next_container = f"catManual{nivel+1}"
                wait.until(EC.presence_of_element_located((By.ID, next_container)))
            time.sleep(0.3)

        # --- Salvar ---
        btn_salvar = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//button[@onclick="salvarCat();"]')
        ))
        btn_salvar.click()
        print(f"✅ Categoria salva no modal (canal {canal_id}).")
        return True

    except Exception as e:
        erro = f"Erro ao preencher categoria no canal {canal_id}: {e}"
        print(f"⚠️ {erro}")
        try:
            driver.find_element(By.XPATH, '//button[@data-dismiss="modal"]').click()
        except:
            pass
        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"{produto_id} - {erro}\n")
        return False
