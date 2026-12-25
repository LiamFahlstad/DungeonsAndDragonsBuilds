from rules.dice import DiceRollCondition, Die
from utils.table_utils import write_table_with_title


def probability_of_success(
    difficulty_class: int, die: Die, condition: DiceRollCondition, bonus: int
):
    # assuming success if roll >= DC
    if difficulty_class - bonus <= 1:
        return 1.0

    if difficulty_class - bonus > die.value:
        return 0.0

    probability = (die.value + bonus - difficulty_class + 1) / die.value
    return _with_condition(probability, condition)


def attack_hit_chance(
    armor_class: int, bonus: int, condition: DiceRollCondition
) -> float:
    """The chance an attack roll of d20 + bonus hits armor_class: a total of
    at least the Armor Class hits, but a 1 on the d20 always misses and a 20
    always hits (2024 Player's Handbook, "Rolling a 1" and Critical Hit). +4
    against AC 15 is 10/20, +10 against AC 5 is 19/20. With Advantage or
    Disadvantage, the higher or lower of two d20s is used."""
    faces = Die.D20.value
    lowest_hitting_face = armor_class - bonus
    hitting_faces = faces - lowest_hitting_face + 1
    hitting_faces = min(max(hitting_faces, 1), faces - 1)
    return _with_condition(hitting_faces / faces, condition)


def critical_hit_chance(condition: DiceRollCondition) -> float:
    """The chance an attack roll is a Critical Hit: a 20 on the d20, 1/20
    (with Advantage, on either of two d20s)."""
    return _with_condition(1 / Die.D20.value, condition)


def _with_condition(probability: float, condition: DiceRollCondition) -> float:
    """The chance of a d20 roll that succeeds with `probability` on one die,
    rolled with Advantage (either of two dice), Disadvantage (both) or
    neither."""
    if condition == DiceRollCondition.NEUTRAL:
        return probability

    if condition == DiceRollCondition.ADVANTAGE:
        return 1 - (1 - probability) ** 2

    if condition == DiceRollCondition.DISADVANTAGE:
        return probability**2

    raise ValueError("Invalid DiceRollCondition")


def calculate_average_damage(
    armor_class: int,
    attack_roll_die: Die,
    attack_roll_condition: DiceRollCondition,
    attack_roll_bonus: int,
    damage_die: Die,
    number_of_damage_dice: int,
    damage_condition: DiceRollCondition,
    damage_bonus: int,
) -> float:
    p = probability_of_success(
        difficulty_class=armor_class,
        die=attack_roll_die,
        condition=attack_roll_condition,
        bonus=attack_roll_bonus,
    )
    if damage_condition == DiceRollCondition.ADVANTAGE:
        base_damage = damage_die.average_with_advantage() * number_of_damage_dice
    elif damage_condition == DiceRollCondition.DISADVANTAGE:
        base_damage = damage_die.average_with_disadvantage() * number_of_damage_dice
    else:
        base_damage = damage_die.average * number_of_damage_dice

    return p * (base_damage + damage_bonus)


def damage_report(
    file,
    attack_roll_die: Die,
    attack_roll_condition: DiceRollCondition,
    attack_roll_bonus: int,
    damage_die: Die,
    number_of_damage_dice: int,
    damage_condition: DiceRollCondition,
    damage_bonus: int,
) -> None:

    headers = [
        "Atk Die",
        "Atk Condition",
        "Atk Bonus",
        "Dmg Die",
        "Dmg Condition",
        "Dmg Bonus",
    ]
    rows = [
        [
            attack_roll_die,
            attack_roll_condition.value,
            attack_roll_bonus,
            damage_die,
            damage_condition.value,
            damage_bonus,
        ]
    ]

    write_table_with_title("Parameters", headers, rows, file)

    file.write("\n")
    headers = []
    row = []

    for ac in range(10, 21):
        avg_damage = calculate_average_damage(
            armor_class=ac,
            attack_roll_die=attack_roll_die,
            attack_roll_condition=attack_roll_condition,
            attack_roll_bonus=attack_roll_bonus,
            damage_die=damage_die,
            number_of_damage_dice=number_of_damage_dice,
            damage_condition=damage_condition,
            damage_bonus=damage_bonus,
        )
        headers.append(f"AC{ac}")
        row.append(f"{avg_damage:.2f}")

    write_table_with_title("Average Damage by AC", headers, [row], file)


if __name__ == "__main__":
    attack_roll_die = Die.D20
    attack_roll_condition = DiceRollCondition.NEUTRAL
    attack_roll_bonus = 5
    damage_die = Die.D10
    number_of_damage_dice = 2
    damage_condition = DiceRollCondition.NEUTRAL
    damage_bonus = 4

    file_name = "damage_report.txt"
    with open(file_name, "w") as file:
        damage_report(
            file=file,
            attack_roll_die=attack_roll_die,
            attack_roll_condition=attack_roll_condition,
            attack_roll_bonus=attack_roll_bonus,
            damage_die=damage_die,
            number_of_damage_dice=number_of_damage_dice,
            damage_condition=damage_condition,
            damage_bonus=damage_bonus,
        )
