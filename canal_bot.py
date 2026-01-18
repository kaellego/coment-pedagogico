import time
import random
import os
from playwright.sync_api import sync_playwright
from ai_engine import GeradorManual

class CanalPontuacaoBot:
    def __init__(self, usuario, senha):
        self.gerador = GeradorManual()
        self.usuario = usuario
        self.senha = senha
        self.nome_usuario = "WELLINGTON SOARES DE MORAES" 
        self.session_file = "sessao_canal.json"
        self.url_canal = "https://semanapedagogica.cadernovirtual.com.br/aluno/canais/11/81"

    def apagar_meu_comentario(self, page):
        try:
            print(f"🗑️ Localizando comentário de {self.nome_usuario}...")
            
            # 1. Aguarda o feed carregar após a postagem
            time.sleep(4) 
            
            # 2. Localiza o botão de lixeira especificamente no seu comentário
            # Usamos um seletor que busca o botão de deletar que está "perto" do seu nome
            meu_btn_lixeira = page.locator("div").filter(has_text=self.nome_usuario).locator('button:has([data-testid="DeleteForeverIcon"])').first
            
            if meu_btn_lixeira.is_visible(timeout=5000):
                meu_btn_lixeira.scroll_into_view_if_needed()
                meu_btn_lixeira.click(force=True)
                print("   Lixeira clicada. Aguardando botão de confirmação...")
                
                # 3. Clica no botão 'Apagar' do modal de confirmação
                # O seletor busca o botão que contém o texto exato do seu HTML
                btn_confirmar = page.locator('button:has-text("Apagar")').last
                btn_confirmar.wait_for(state="visible", timeout=3000)
                btn_confirmar.click()
                print("✅ Comentário apagado com sucesso!")
            else:
                print("⚠️ Não encontrei o botão de apagar no seu comentário.")
        except Exception as e:
            print(f"⚠️ Falha na exclusão: {e}")
            page.keyboard.press("Escape") # Fecha o modal se ele travou aberto

    def realizar_comentario(self, page):
        try:
            editor_selector = ".ql-editor"
            page.wait_for_selector(editor_selector, timeout=10000)
            
            msg = self.gerador.obter_comentario("GERAL")
            print(f"✍️ Comentando: {msg[:40]}...")
            
            # Injeção rápida de texto
            js_code = """
            (args) => {
                const el = document.querySelector(args.sel);
                if (el) {
                    el.innerHTML = "<p>" + args.texto + "</p>";
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                }
            }
            """
            page.evaluate(js_code, {"sel": editor_selector, "texto": msg})
            
            # Ativa o botão de envio
            page.focus(editor_selector)
            page.keyboard.press("Space") 
            time.sleep(1)
            
            # Clica no botão Enviar
            page.locator('button:has-text("Enviar")').click(force=True)
            
            # CHAMA A FUNÇÃO DE APAGAR
            self.apagar_meu_comentario(page)

        except Exception as e:
            print(f"⚠️ Erro no envio: {e}")
            page.reload()

    def rodar(self, total=50):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            
            if os.path.exists(self.session_file):
                context = browser.new_context(storage_state=self.session_file)
            else:
                context = browser.new_context()

            page = context.new_page()
            context.set_default_timeout(60000)

            try:
                print(f"🌐 Acessando: {self.url_canal}")
                page.goto(self.url_canal, wait_until="domcontentloaded")
                time.sleep(5)

                if "canais" not in page.url:
                    page.goto("https://semanapedagogica.cadernovirtual.com.br/aluno/")
                    page.locator('input').first.fill(self.usuario)
                    page.locator('input[type="password"]').fill(self.senha)
                    page.click('button:has-text("Entrar")')
                    page.wait_for_url("**/canais/**", timeout=60000)
                    context.storage_state(path=self.session_file)

                for i in range(total):
                    print(f"\n--- Moeda {i+1}/{total} ---")
                    # Rola para a área dos comentários
                    page.evaluate("window.scrollTo(0, 600)")
                    self.realizar_comentario(page)
                    time.sleep(2)

            finally:
                browser.close()

if __name__ == "__main__":
    bot = CanalPontuacaoBot("75359006153", "123")
    bot.rodar(total=200)