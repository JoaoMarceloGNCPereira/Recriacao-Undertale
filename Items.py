
class Backpack:
    def __init__(self, listItems=None):
        self.listItems = [] if listItems is None else listItems
        self.equipped_weapon = None

    def addItem(self, item):
        self.listItems.append(item)

    def removeItem(self, item):
        self.listItems.remove(item)
        if self.equipped_weapon is item:
            self.equipped_weapon = None

    def consume_item(self, item):
        if item not in self.listItems or item.quantity <= 0:
            return False
        item.quantity -= 1
        if item.quantity == 0:
            self.removeItem(item)
        return True

    def equip_weapon(self, item):
        if (item not in self.listItems or not isinstance(item, Weapon)
                or item.quantity <= 0 or item.durability_ratio <= 0):
            return False
        # Confirmar a arma equipada novamente a desequipa.
        self.equipped_weapon = None if self.equipped_weapon is item else item
        return True

    @property
    def attack_type(self):
        if self.equipped_weapon is None or self.equipped_weapon.durability_ratio <= 0:
            return "sword"
        return self.equipped_weapon.weapon_type

    def printList(self):
        for item in self.listItems:
            print(item)


# =======================
#         ITEMS
# =======================

# The durability of an item goes from 0 - 1
# Also, the rarity goes from 0 - 1, and it can be used as a multiplier for the item stats

class Item:
    def __init__(self, name: str, price: int, totalDurability: float, currentDurability: float, rarity: float, description: str, quantity: int = 1):
        self.name = name
        self.price = price
        self.totalDurability = totalDurability
        self.currentDurability = currentDurability
        self.rarity = rarity
        self.description = description
        self.quantity = quantity

    @property
    def durability_ratio(self):
        if self.totalDurability <= 0:
            return 0
        return max(0, min(1, self.currentDurability / self.totalDurability))

    def printStats(self):
        print(self.name)
        print(self.price)
        print(self.currentDurability, "/", self.totalDurability)
        print(self.rarity)
        print(self.description)


class Potion(Item):
    def __init__(self, name: str, price: int, totalDurability: float, currentDurability: float,
                 rarity: float, description: str, pointsCure: int, pointsStrength: int, pointsDefense: int, quantity: int = 1):
        super().__init__(name, price, totalDurability, currentDurability, rarity, description, quantity)
        self.pointsCure = pointsCure
        self.pointsStrength = pointsStrength
        self.pointsDefense = pointsDefense

    def printStats(self):
        super().printStats()
        print(self.pointsCure, "/", self.pointsStrength, "/", self.pointsDefense)




class Weapon(Item):
    def __init__(self, name: str, price: int, totalDurability: float, currentDurability: float,
                 rarity: float, description: str, damageMax: float, damageMin: float,
                 chanceHit: float, chanceCritical: float, damageMultiplier: float, weapon_type: str = "sword"):
        super().__init__(name, price, totalDurability, currentDurability, rarity, description)
        self.damageMax = damageMax
        self.damageMin = damageMin
        self.chanceHit = chanceHit
        self.chanceCritical = chanceCritical
        self.damageMultiplier = damageMultiplier
        self.weapon_type = weapon_type

    def printStats(self):
        super().printStats()
        print(self.damageMin, "-", self.damageMax)
        print(self.chanceHit, "-", self.chanceCritical)
        print(self.damageMultiplier)


# ===================
#   Items Creator
# ===================


class ItemsCreator:

    def createItem(self, name: str, price: int, totalDurability: float, currentDurability: float, rarity: float, description: str, quantity: int = 1):
        NewItem = Item(name, price, totalDurability, currentDurability, rarity, description, quantity)
        return NewItem


    def createPotion(self, type: str, price: int, rarity: float, pointsCure=0, pointsStrength=0, pointsDefense=0, quantity: int = 1):
        if type.lower() == "healing":
            newPotion = Potion("Potion of Healing", price, 1, 1, rarity,
                               "A formidable drink that heals your wounds", 10, 0, 0)
        elif type.lower() == "strength":
            newPotion = Potion("Potion of Strength", price, 1, 1, rarity,
                               "Somehow you feel stronger after drinking it", 0, 10, 0)
        elif type.lower() == "defense":
            newPotion = Potion("Potion of Defense", price, 1, 1, rarity,
                               "You feel as strong as an armored knight", 0, 0, 10)
        elif type.lower() == "special":
            newPotion = Potion("Special Potion", price, 1, 1, rarity,
                               "It is a mix of all potions", pointsCure, pointsStrength, pointsDefense)
        else:
            newPotion = Potion("Potion of Nothing", price, 1, 1, rarity, "I actually think its just old and plain water", 1, 0, 0)

        newPotion.quantity = quantity
        return newPotion


    def createSword(self, name: str, price: int, currentDurability: float,
                 rarity: float, description: str, damageMax: float, damageMin: float):
        newSword = Weapon(name, price, 1, currentDurability, rarity, description,
                        damageMax, damageMin, chanceHit=0.9, chanceCritical=0.1, damageMultiplier=2)
        return newSword

    def createBow(self, name: str, price: int, currentDurability: float,
                 rarity: float, description: str, damageMax: float, damageMin: float):
        newBow = Weapon(name, price, 1, currentDurability, rarity, description,
                        damageMax, damageMin, chanceHit=0.7, chanceCritical=0.2, damageMultiplier=3, weapon_type="bow")
        return newBow
    def createMagicStaff(self, name: str, price: int, currentDurability: float,
                 rarity: float, description: str, damageMax: float, damageMin: float):
        newBow = Weapon(name, price, 1, currentDurability, rarity, description,
                        damageMax, damageMin, chanceHit=0.8, chanceCritical=0.5, damageMultiplier=1.5, weapon_type="staff")
        return newBow
