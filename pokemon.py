

import random
import sys
import time

# Evita erro de acentos em terminais que não usam UTF-8
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ---------- Tabela de tipos (atacante -> defensor) ----------
# 2.0 = super efetivo, 0.5 = pouco efetivo
VANTAGENS = {
    ("Fogo", "Planta"): 2.0,
    ("Fogo", "Água"): 0.5,
    ("Fogo", "Fogo"): 0.5,
    ("Água", "Fogo"): 2.0,
    ("Água", "Planta"): 0.5,
    ("Água", "Água"): 0.5,
    ("Planta", "Água"): 2.0,
    ("Planta", "Fogo"): 0.5,
    ("Planta", "Planta"): 0.5,
    ("Elétrico", "Água"): 2.0,
    ("Elétrico", "Planta"): 0.5,
    ("Elétrico", "Elétrico"): 0.5,
}


def multiplicador(tipo_golpe, tipo_defensor):
    return VANTAGENS.get((tipo_golpe, tipo_defensor), 1.0)


# ---------- Classes ----------
class Golpe:
    def __init__(self, nome, tipo, poder, precisao):
        self.nome = nome
        self.tipo = tipo
        self.poder = poder
        self.precisao = precisao  # 0 a 100


class Pokemon:
    def __init__(self, nome, tipo, hp, ataque, defesa, velocidade, golpes):
        self.nome = nome
        self.tipo = tipo
        self.hp_max = hp
        self.hp = hp
        self.ataque = ataque
        self.defesa = defesa
        self.velocidade = velocidade
        self.golpes = golpes
        self.pocoes = 2

    @property
    def desmaiou(self):
        return self.hp <= 0

    def barra_hp(self, tamanho=20):
        cheio = round(tamanho * self.hp / self.hp_max)
        return "[" + "#" * cheio + "-" * (tamanho - cheio) + "]"

    def status(self):
        return f"{self.nome:<11} ({self.tipo}) {self.barra_hp()} {self.hp}/{self.hp_max}"

    def usar_pocao(self):
        if self.pocoes == 0:
            print("  Acabaram as poções!")
            return False
        cura = min(30, self.hp_max - self.hp)
        self.hp += cura
        self.pocoes -= 1
        print(f"  {self.nome} recuperou {cura} de HP! (poções restantes: {self.pocoes})")
        return True

    def atacar(self, alvo, golpe):
        print(f"\n{self.nome} usou {golpe.nome}!")
        time.sleep(0.6)

        if random.randint(1, 100) > golpe.precisao:
            print("  Errou o golpe!")
            return

        # Fórmula simplificada de dano
        base = (golpe.poder * self.ataque / alvo.defesa) / 2 + 2
        mult = multiplicador(golpe.tipo, alvo.tipo)
        critico = 1.5 if random.random() < 0.1 else 1.0
        aleatorio = random.uniform(0.85, 1.0)
        dano = max(1, int(base * mult * critico * aleatorio))

        alvo.hp = max(0, alvo.hp - dano)

        if critico > 1:
            print("  Golpe crítico!")
        if mult > 1:
            print("  É super efetivo!")
        elif mult < 1:
            print("  Não é muito efetivo...")
        print(f"  {alvo.nome} perdeu {dano} de HP.")


# ---------- Pokémon disponíveis ----------
def criar_pokemon(nome):
    if nome == "Charmander":
        return Pokemon("Charmander", "Fogo", 110, 52, 43, 65, [
            Golpe("Arranhão", "Normal", 40, 100),
            Golpe("Brasas", "Fogo", 40, 100),
            Golpe("Lança-Chamas", "Fogo", 90, 85),
            Golpe("Investida", "Normal", 50, 95),
        ])
    if nome == "Squirtle":
        return Pokemon("Squirtle", "Água", 115, 48, 65, 43, [
            Golpe("Investida", "Normal", 50, 95),
            Golpe("Jato d'Água", "Água", 40, 100),
            Golpe("Hidro Bomba", "Água", 90, 80),
            Golpe("Mordida", "Normal", 60, 100),
        ])
    if nome == "Bulbasaur":
        return Pokemon("Bulbasaur", "Planta", 118, 49, 49, 45, [
            Golpe("Investida", "Normal", 50, 95),
            Golpe("Chicote de Vinha", "Planta", 45, 100),
            Golpe("Folha Navalha", "Planta", 55, 95),
            Golpe("Raio Solar", "Planta", 100, 75),
        ])
    if nome == "Pikachu":
        return Pokemon("Pikachu", "Elétrico", 95, 55, 40, 90, [
            Golpe("Investida", "Normal", 50, 95),
            Golpe("Choque do Trovão", "Elétrico", 40, 100),
            Golpe("Cauda de Ferro", "Normal", 70, 80),
            Golpe("Trovão", "Elétrico", 90, 75),
        ])
    raise ValueError(nome)


NOMES = ["Charmander", "Squirtle", "Bulbasaur", "Pikachu"]


# ---------- Entrada do jogador ----------
def ler_opcao(prompt, minimo, maximo):
    while True:
        entrada = input(prompt).strip()
        if entrada.isdigit() and minimo <= int(entrada) <= maximo:
            return int(entrada)
        print(f"  Digite um número de {minimo} a {maximo}.")


def escolher_pokemon():
    print("=== Escolha seu Pokémon ===")
    for i, nome in enumerate(NOMES, 1):
        p = criar_pokemon(nome)
        print(f" {i}. {p.nome:<11} Tipo: {p.tipo:<8} HP {p.hp_max}  ATQ {p.ataque}  DEF {p.defesa}  VEL {p.velocidade}")
    escolha = ler_opcao("Sua escolha: ", 1, len(NOMES))
    return criar_pokemon(NOMES[escolha - 1])


def turno_jogador(jogador, inimigo):
    """Retorna True se o jogador agiu, False se fugiu."""
    while True:
        print("\n--- Seu turno ---")
        print(" 1. Atacar")
        print(f" 2. Usar poção ({jogador.pocoes})")
        print(" 3. Fugir")
        acao = ler_opcao("O que fazer? ", 1, 3)

        if acao == 1:
            print()
            for i, g in enumerate(jogador.golpes, 1):
                print(f" {i}. {g.nome:<18} ({g.tipo}) poder {g.poder}, precisão {g.precisao}%")
            print(" 0. Voltar")
            g = ler_opcao("Golpe: ", 0, len(jogador.golpes))
            if g == 0:
                continue
            jogador.atacar(inimigo, jogador.golpes[g - 1])
            return True
        if acao == 2:
            if jogador.usar_pocao():
                return True
            continue
        if acao == 3:
            print("Você fugiu da batalha!")
            return False


def turno_inimigo(inimigo, jogador):
    # Às vezes usa poção quando está com pouco HP; senão escolhe um golpe
    if inimigo.hp < inimigo.hp_max * 0.25 and inimigo.pocoes > 0 and random.random() < 0.5:
        print(f"\n{inimigo.nome} (inimigo) usou uma poção!")
        inimigo.usar_pocao()
        return
    # Prefere golpes com vantagem de tipo
    golpes = inimigo.golpes
    pesos = [multiplicador(g.tipo, jogador.tipo) * g.poder * g.precisao for g in golpes]
    golpe = random.choices(golpes, weights=pesos)[0]
    inimigo.atacar(jogador, golpe)


# ---------- Batalha ----------
def batalha():
    jogador = escolher_pokemon()
    inimigo = criar_pokemon(random.choice([n for n in NOMES if n != jogador.nome]))

    print(f"\nUm {inimigo.nome} selvagem apareceu!")
    time.sleep(1)

    while not jogador.desmaiou and not inimigo.desmaiou:
        print("\n" + "=" * 52)
        print("Inimigo:", inimigo.status())
        print("Você:   ", jogador.status())

        # Quem é mais rápido ataca primeiro
        if jogador.velocidade >= inimigo.velocidade:
            if not turno_jogador(jogador, inimigo):
                return
            if not inimigo.desmaiou:
                turno_inimigo(inimigo, jogador)
        else:
            turno_inimigo(inimigo, jogador)
            if not jogador.desmaiou:
                if not turno_jogador(jogador, inimigo):
                    return

    print("\n" + "=" * 52)
    if inimigo.desmaiou:
        print(f"{inimigo.nome} desmaiou! Você venceu!")
    else:
        print(f"{jogador.nome} desmaiou... Você perdeu.")


def main():
    while True:
        batalha()
        if input("\nJogar de novo? (s/n): ").strip().lower() != "s":
            print("Até a próxima, treinador!")
            break
        print()
    input("\nPressione Enter para sair...")


if __name__ == "__main__":
    main()