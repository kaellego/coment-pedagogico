import time
import random
import os
from playwright.sync_api import sync_playwright
from ai_engine import GeradorComentarios

class BotEngajamento:
    def __init__(self, usuario, senha):
        self.gerador = GeradorComentarios()
        self.usuario = usuario
        self.senha = senha
        self.session_file = "sessao.json"
        self.url_social = "https://semanapedagogica.cadernovirtual.com.br/aluno/social"

    def comentar_e_apagar(self, page):
        # 1. Localiza todos os campos de comentário visíveis no feed
        # Geralmente são inputs ou áreas de texto com "Escreva um comentário"
        comentarios = page.locator('input[placeholder*="comentário"], textarea[placeholder*="comentário"]')
        
        count = comentarios.count()
        print(f"🔍 Encontradas {count} postagens para interagir.")

        for i in range(count):
            try:
                print(f"👉 Interagindo com a postagem {i+1}...")
                
                # Rola até a postagem para garantir que está visível
                comentarios.nth(i).scroll_into_view_if_needed()
                
                # Escreve o comentário
                msg = self.gerador.obter_frase()
                comentarios.nth(i).fill(msg)
                page.keyboard.press("Enter")
                
                print(f"   ✅ Comentado: {msg} (Aguardando moeda...)")
                time.sleep(3) # Tempo para o sistema processar a moeda

                # 2. Apagar o próprio comentário
                # O sistema costuma mostrar um ícone de lixeira ou "X" ao lado do SEU comentário
                # Vamos buscar o botão de excluir que acabou de aparecer
                botao_excluir = page.locator('button:has([data-testid="DeleteIcon"]), button:has-text("Excluir")').first
                if botao_excluir.is_visible():
                    botao_excluir.click()
                    # Confirma no modal se aparecer
                    page.locator('button:has-text("Sim"), button:has-text("Confirmar")').click()
                    print("   🗑️ Comentário apagado.")
                
                time.sleep(2) # Pausa rápida entre postagens diferentes

            except Exception as e:
                print(f"   ⚠️ Pulei esta postagem: {e}")
                continue

    def rodar(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=100)
            
            if os.path.exists(self.session_file):
                context = browser.new_context(storage_state=self.session_file)
            else:
                context = browser.new_context()

            page = context.new_page()
            page.goto(self.url_social, wait_until="domcontentloaded")

            # Login se necessário
            if "social" not in page.url:
                page.goto("https://semanapedagogica.cadernovirtual.com.br/aluno/")
                page.locator('input').first.fill(self.usuario)
                page.locator('input[type="password"]').fill(self.senha)
                page.click('button:has-text("Entrar")')
                page.wait_for_url("**/social")
                context.storage_state(path=self.session_file)

            # Executa a maratona de comentários
            # Você pode rodar isso várias vezes ou dar scroll para carregar mais
            for _ in range(5): # Faz 5 "ciclos" de varredura no feed
                self.comentar_e_apagar(page)
                print("Scrolling para carregar mais postagens...")
                page.mouse.wheel(0, 2000)
                time.sleep(3)

            browser.close()

if __name__ == "__main__":
    bot = BotEngajamento("75359006153", "123")
    bot.rodar()