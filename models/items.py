"""Modelos originais de itens, com nomes padronizados e sem dependência do Pygame."""


class Backpack:
    """Lista de objetos e referência da arma equipada; equipar não remove da lista."""

    def __init__(self, items=None):
        self.items = [] if items is None else items
        self.equipped_weapon = None

    def add_item(self, item):
        self.items.append(item)

    def remove_item(self, item):
        self.items.remove(item)
        if self.equipped_weapon is item:
            self.equipped_weapon = None

    def consume_item(self, item):
        """Retira uma unidade; remove a entrada apenas quando ela chega a zero."""
        if item not in self.items or item.quantity <= 0:
            return False
        item.quantity -= 1
        if item.quantity == 0:
            self.remove_item(item)
        return True

    def equip_weapon(self, item):
        """Alterna a arma equipada, recusando itens ausentes, vazios ou quebrados."""
        if (
            item not in self.items
            or not isinstance(item, Weapon)
            or item.quantity <= 0
            or item.durability_ratio <= 0
        ):
            return False
        # Confirmar a arma equipada novamente a desequipa.
        self.equipped_weapon = None if self.equipped_weapon is item else item
        return True

    @property
    def attack_type(self):
        if self.equipped_weapon is None or self.equipped_weapon.durability_ratio <= 0:
            return "sword"
        return self.equipped_weapon.weapon_type

    def print_items(self):
        for item in self.items:
            print(item)


# =======================
#         ITEMS
# =======================

# The durability of an item goes from 0 - 1
# Also, the rarity goes from 0 - 1, and it can be used as a multiplier for the item stats


class Item:
    """Atributos comuns. Durabilidade e quantidade são medidas independentes."""

    def __init__(
        self,
        name: str,
        price: int,
        max_durability: float,
        durability: float,
        rarity: float,
        description: str,
        quantity: int = 1,
    ):
        self.name = name
        self.price = price
        self.max_durability = max_durability
        self.durability = durability
        self.rarity = rarity
        self.description = description
        self.quantity = quantity

    @property
    def durability_ratio(self):
        """Fração de durabilidade entre 0 e 1, segura mesmo com máximo igual a zero."""
        if self.max_durability <= 0:
            return 0
        return max(0, min(1, self.durability / self.max_durability))

    def print_stats(self):
        print(self.name)
        print(self.price)
        print(self.durability, "/", self.max_durability)
        print(self.rarity)
        print(self.description)


class Potion(Item):
    """Consumível que fornece cura e/ou bônus; o controlador aplica esses valores."""

    def __init__(
        self,
        name: str,
        price: int,
        max_durability: float,
        durability: float,
        rarity: float,
        description: str,
        healing_points: int,
        strength_points: int,
        defense_points: int,
        quantity: int = 1,
    ):
        super().__init__(
            name, price, max_durability, durability, rarity, description, quantity
        )
        self.healing_points = healing_points
        self.strength_points = strength_points
        self.defense_points = defense_points

    def print_stats(self):
        super().print_stats()
        print(self.healing_points, "/", self.strength_points, "/", self.defense_points)


class Weapon(Item):
    """Arma individual com durabilidade, tipo e parâmetros do futuro ataque."""

    def __init__(
        self,
        name: str,
        price: int,
        max_durability: float,
        durability: float,
        rarity: float,
        description: str,
        max_damage: float,
        min_damage: float,
        hit_chance: float,
        critical_chance: float,
        damage_multiplier: float,
        weapon_type: str = "sword",
    ):
        super().__init__(name, price, max_durability, durability, rarity, description)
        self.max_damage = max_damage
        self.min_damage = min_damage
        self.hit_chance = hit_chance
        self.critical_chance = critical_chance
        self.damage_multiplier = damage_multiplier
        self.weapon_type = weapon_type

    def print_stats(self):
        super().print_stats()
        print(self.min_damage, "-", self.max_damage)
        print(self.hit_chance, "-", self.critical_chance)
        print(self.damage_multiplier)


# ===================
#   Items Creator
# ===================


class ItemFactory:
    """Cria os mesmos presets originais de poções e armas, sem mudar seus valores."""

    def create_item(
        self,
        name: str,
        price: int,
        max_durability: float,
        durability: float,
        rarity: float,
        description: str,
        quantity: int = 1,
    ):
        """Cria um item comum, sem ação especial de batalha."""
        return Item(
            name, price, max_durability, durability, rarity, description, quantity
        )

    def create_potion(
        self,
        potion_type: str,
        price: int,
        rarity: float,
        healing_points=0,
        strength_points=0,
        defense_points=0,
        quantity: int = 1,
    ):
        """Os presets têm efeitos fixos; apenas special usa os pontos recebidos."""
        if potion_type.lower() == "healing":
            potion = Potion(
                "Potion of Healing",
                price,
                1,
                1,
                rarity,
                "A formidable drink that heals your wounds",
                10,
                0,
                0,
            )
        elif potion_type.lower() == "strength":
            potion = Potion(
                "Potion of Strength",
                price,
                1,
                1,
                rarity,
                "Somehow you feel stronger after drinking it",
                0,
                10,
                0,
            )
        elif potion_type.lower() == "defense":
            potion = Potion(
                "Potion of Defense",
                price,
                1,
                1,
                rarity,
                "You feel as strong as an armored knight",
                0,
                0,
                10,
            )
        elif potion_type.lower() == "special":
            potion = Potion(
                "Special Potion",
                price,
                1,
                1,
                rarity,
                "It is a mix of all potions",
                healing_points,
                strength_points,
                defense_points,
            )
        else:
            potion = Potion(
                "Potion of Nothing",
                price,
                1,
                1,
                rarity,
                "I actually think its just old and plain water",
                1,
                0,
                0,
            )

        potion.quantity = quantity
        return potion

    def create_sword(
        self,
        name: str,
        price: int,
        durability: float,
        rarity: float,
        description: str,
        max_damage: float,
        min_damage: float,
    ):
        sword = Weapon(
            name,
            price,
            1,
            durability,
            rarity,
            description,
            max_damage,
            min_damage,
            hit_chance=0.9,
            critical_chance=0.1,
            damage_multiplier=2,
        )
        return sword

    def create_bow(
        self,
        name: str,
        price: int,
        durability: float,
        rarity: float,
        description: str,
        max_damage: float,
        min_damage: float,
    ):
        weapon = Weapon(
            name,
            price,
            1,
            durability,
            rarity,
            description,
            max_damage,
            min_damage,
            hit_chance=0.7,
            critical_chance=0.2,
            damage_multiplier=3,
            weapon_type="bow",
        )
        return weapon

    def create_magic_staff(
        self,
        name: str,
        price: int,
        durability: float,
        rarity: float,
        description: str,
        max_damage: float,
        min_damage: float,
    ):
        weapon = Weapon(
            name,
            price,
            1,
            durability,
            rarity,
            description,
            max_damage,
            min_damage,
            hit_chance=0.8,
            critical_chance=0.5,
            damage_multiplier=1.5,
            weapon_type="staff",
        )
        return weapon

    def create_axe(
        self, name, price, durability, rarity, description, max_damage, min_damage
    ):
        """Machado usa o mesmo modelo Weapon e um minijogo de lançamento."""
        return Weapon(
            name,
            price,
            1,
            durability,
            rarity,
            description,
            max_damage,
            min_damage,
            hit_chance=1,
            critical_chance=0,
            damage_multiplier=2,
            weapon_type="axe",
        )
