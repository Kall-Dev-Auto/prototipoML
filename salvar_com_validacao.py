
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

def salvar_com_validacao(driver, wait, produto_id, log_path):
    try:
        # Clica no botão de salvar
        wait.until(EC.element_to_be_clickable((By.XPATH, '//button[contains(@onclick, "salveProduct")]'))).click()
        # Aguarda mensagem de sucesso
        wait.until(EC.text_to_be_present_in_element(
            (By.ID, "mensagemProduto"),
            "Produto atualizado com sucesso."
        ))
        print("📥 Produto salvo com sucesso.")
    except Exception as e:
        erro = f"Erro ao salvar produto: {e}"
        print(f"⚠️ {erro}")
        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"{produto_id} - {erro}\n")
        raise
