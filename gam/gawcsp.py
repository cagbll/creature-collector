import tkinter as tk
from tkinter import messagebox
import sys

# Global exception hook to capture unhandled exceptions to a logfile
def _global_excepthook(exc_type, exc_value, exc_tb):
    import traceback
    tb = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
    with open('gaw_error.log', 'a', encoding='utf-8') as f:
        f.write('\n--- Unhandled exception ---\n')
        f.write(tb)
    # try to show a popup with the traceback (best-effort)
    try:
        root = tk._default_root
        if root:
            messagebox.showerror("Unhandled Exception", tb)
    except Exception:
        # if even the popup fails, we already logged to file
        pass

sys.excepthook = _global_excepthook
import random
import json
import time



class Game:
    def unlock_dex_entry(self, name):
        # Unlock dex entry by name (called when you get/evolve a creature)
        for eid, (n, unlocked) in self.dex_entries.items():
            if n == name:
                self.dex_entries[eid] = (n, True)
                break

    def __init__(self, root):
        self.root = root
        self.root.title("Creature Collector")
        # ensure Tk exceptions are routed to our logger
        def tk_exc_handler(exc, val, tb):
            import traceback
            self.log_msg('Uncaught Tk exception:')
            tb_lines = traceback.format_exception(exc, val, tb)
            for line in tb_lines:
                self.log_msg(line.rstrip())
            # also show a popup so the user notices immediately
            try:
                messagebox.showerror('Tk Error', ''.join(tb_lines))
            except Exception:
                pass
        self.root.report_callback_exception = tk_exc_handler
        self.creaturelist = []
        self.gamepad = False
        self.iscreatureevolved = False
        self.is_studying = False
        self.battle = None
        self.evolutions = {
            "Fire Egg": ["Fire Egg", "Fuegarachnid", "Tarankatoa"],
            "Water Egg": ["Water Egg", "Doog", "Swoog"],
            "Leaf Egg": ["Leaf Egg", "Leaf Eggg", "Electraplanta"],
            "Rock Egg": ["Rock Egg", "Rocelin", "Divaroccia"],
            "Bird Egg": ["Bird Egg", "Pijohn", "Pablo-o"],
            "Electric Egg": ["Electric Egg", "Seturmsla", "Cotursla"],
        }
        # Dex entry unlock flags (for demo, all True; wire up as needed)
        # Dex entries: (name, unlocked) -- now all start locked, unlock as you get creatures
        self.dex_entries = {
            1: ("Fire Egg", False),
            2: ("Fuegarachnid", False),
            3: ("Tarankatoa", False),
            4: ("Water Egg", False),
            5: ("Doog", False),
            6: ("Swoog", False),
            7: ("Leaf Egg", False),
            8: ("Leaf Eggg", False),
            9: ("Electraplanta", False),
            10: ("Rock Egg", False),
            11: ("Rocelin", False),
            12: ("Divaroccia", False),
            13: ("Bird Egg", False),
            14: ("Pijohn", False),
            15: ("Pablo-o", False),
            16: ("Electric Egg", False),
            17: ("Seturmsla", False),
            18: ("Cotursla", False),
        }
        self.dex_lore = {
            1: "This egg has the symbol of fire engraved on it, if you were to put it in a fireplace, it probably would keep your house warm for years!",
            2: "The egg has hatched! This little spider makes flame covered webs that allow its prey to be cooked right to its liking, it likes well done.",
            3: "The creature has breached its full potential, instead of staying in their web, this creature expands their web throughout entire forests, claiming the area for their own, well done is too raw for this creature.",
            4: "This egg has the symbol of water on it and a tail resembling a prince ruperts drop, if you were to feel it with your hand, the top half feels as hard as a rock, while the lower half is slimy.",
            5: "The egg has hatched! The liquid that the majority of this creature’s body is made of allows it to reside within its shell, even though said shell is far too small, this creature can also slide over water.",
            6: "The creature has breached its full potential, their shell has quintupled in size and is as hard as diamond, nothing can pass, most mistake these creatures for rocks and try to kick the rock, breaking their foot.",
            7: "This egg has a plant like outer layer, if you put your ear right next to it, you may hear mischievous laughter",
            8: "The egg has hatched? Prey of this creature find sharp petals lashing out at them, before being rendered immoble by the attacks.",
            9: "The creature has breached its full potential, the vines of this creature resemble bolts of lightning to stir off predators, if you were to be entangled in its vines, the poison would feel like being struck with volts beyond measure.",
            10: "Uhh, is this an egg? It resembles a purple gemstone and feels as such, but tests noticed a faint heartbeat in the rock, so maybe.",
            11: "The egg (Or gemstone?) has… hatched? The little face popping out can in fact speak any language spoken to it, and has a very insightful outlook on life.",
            12: "The creature(?) has breached its full potential, it relishes in its own beauty and its self worth is at an all time high, attempts to quiet the creature down have been rendered unsuccessful from its rocks being seemingly, impenetrable.",
            13: "This egg has splurges of blue on it on it and it somewhat resembles the sky, the egg is super light and weighs about 7.5 grams",
            14: "The egg has hatched! Really long bird is able to produce gas from its legs as a form of attack for predators, it also really likes to drink matte tea, and eat the leaves afterwards.",
            15: "The creature has breached its full potential, although its body is very large, this creature can still fly by using its gas as helium, making its balloon like body levitate, the sheer amount of tea it has drank made it quite the distinguished gentleman.",
            16: "This egg has purple electricity going straight into its epicenter, this egg alone could power a house for around 6 months, touching it makes one's hair stand up immediately, and then shocks them thoroughly.",
            17: "The egg has hatched! This mini turtle is very loyal, if it can line up a shot, it is more than willing to blast anything and anyone at will: erasing them. It is slow though, so give it a second.",
            18: "The creature has breached its full potential, the cannon on its back absorbs energy from anything and everything in the radius, one blast from this creature could cut an entire tower in two and power all of Newark for around 4 years.",
        }

        # UI
        self.log = tk.Text(root, width=80, height=20, state=tk.DISABLED, wrap=tk.WORD)
        self.log.pack(padx=8, pady=8)
        self.image_label = tk.Label(root)
        self.image_label.pack(padx=8, pady=8)
        self.buttons_frame = tk.Frame(root)
        self.buttons_frame.pack(padx=8, pady=8)

        # Load saved game if exists
        self.load_game()

        # Start flow
        self.show_intro()

    def save_game(self):
        save_data = {"creatures": self.creaturelist, "gamepad": self.gamepad}
        with open("savefile.json", "w") as file:
            json.dump(save_data, file)
        self.log_msg("Game saved.")

    def load_game(self):
        try:
            with open("savefile.json", "r") as file:
                save_data = json.load(file)
                self.creaturelist = save_data.get("creatures", [])
                self.gamepad = save_data.get("gamepad", False)
            self.log_msg("Game loaded successfully.")
        except FileNotFoundError:
            self.creaturelist = []

    def log_msg(self, text):
        self.log.config(state=tk.NORMAL)
        self.log.insert(tk.END, str(text) + "\n")
        self.log.see(tk.END)
        self.log.config(state=tk.DISABLED)

    def display_image(self, name):
        try:
            img = tk.PhotoImage(file=f"{name}.png")
            self.image_label.config(image=img)
            self.image_label.image = img  # keep reference to prevent garbage collection
        except Exception as e:
            self.log_msg(f"Could not load image for {name}: {e}")
            self.image_label.config(image='')

    def clear_buttons(self):
        for w in self.buttons_frame.winfo_children():
            w.destroy()

    def show_options(self, options):
        # options: list of (label, callback)
        self.clear_buttons()
        for label, cb in options:
            b = tk.Button(self.buttons_frame, text=label, width=30, command=cb)
            b.pack(pady=2)

    def show_intro(self):
        self.log_msg("Welcome to Creature Collector!")
        self.show_options([
            ("Begin Adventure", lambda: self.show_egg_choices()),
            ("Quit", self.root.quit),
        ])

    def show_egg_choices(self):
        self.log_msg("Pick an egg to start with:")
        eggs = [
            ("Fire egg", self.pick_egg_fire),
            ("Water egg", self.pick_egg_water),
            ("Leaf egg", self.pick_egg_leaf),
            ("Rock egg", self.pick_egg_rock),
            ("Bird egg", self.pick_egg_bird),
            ("Electric egg", self.pick_egg_electric),
        ]
        self.show_options(eggs)

    def add_egg(self, base, Type, name, health, attack, defense, speed):
        self.creaturelist.append({"base": base, "Type": Type, "name": name, "xp": 0, "level": 1, "stage": 1, "health": health, "attack": attack, "defense": defense, "speed": speed})
        self.unlock_dex_entry(name)
        self.log_msg(f"You collected the {name}!")
        self.display_image(name)
        self.show_study_prompt()

    def pick_egg_fire(self):
        self.add_egg("Fire Egg", "Fire", "Fire Egg", 17, 7, 4, 4)

    def pick_egg_water(self):
        self.add_egg("Water Egg", "Water", "Water Egg", 19, 5, 8, 2)

    def pick_egg_leaf(self):
        self.add_egg("Leaf Egg", "Leaf", "Leaf Egg", 12, 8, 2, 7)

    def pick_egg_rock(self):
        self.add_egg("Rock Egg", "Rock", "Rock Egg", 20, 3, 10, 1)

    def pick_egg_bird(self):
        self.add_egg("Bird Egg", "Air", "Bird Egg", 7, 13, 1, 10)

    def pick_egg_electric(self):
        self.add_egg("Electric Egg", "Electric", "Electric Egg", 6, 10, 2, 8)

    def show_study_prompt(self):
        # Allow the user to type a custom study time in minutes
        self.log_msg("Study to gain XP. Enter minutes to study:")
        self.clear_buttons()
        entry = tk.Entry(self.buttons_frame)
        entry.pack(pady=4)

        def start_from_entry():
            if self.is_studying:
                self.log_msg("Already studying — finish current study first.")
                return
            val = entry.get()
            try:
                minutes = int(val)
                if minutes <= 0:
                    raise ValueError()
            except ValueError:
                self.log_msg("Please enter a positive integer for minutes.")
                return
            self.study(minutes)

        def cancel():
            self.show_gamepad()

        start_btn = tk.Button(self.buttons_frame, text="Start Study", width=20, command=start_from_entry)
        start_btn.pack(pady=2)
        cancel_btn = tk.Button(self.buttons_frame, text="Cancel", width=20, command=cancel)
        cancel_btn.pack(pady=2)

    def study(self, minutes):
        try:
            if self.is_studying:
                self.log_msg("Already studying — finish current study first.")
                return
            self.is_studying = True
            self.log_msg(f"Studying for {minutes} minutes...")
            # schedule completion without blocking the UI
            gainedxp = minutes * 3.5

            if not self.creaturelist:
                self.log_msg("No creatures in party.")
                return

            def finish_study():
                try:
                    # present creature choices; capture gainedxp in closure
                    def make_choice_cb(idx, xp):
                        def cb():
                            try:
                                selected = self.creaturelist[idx]
                                selected["xp"] += xp
                                self.log_msg(f"{selected['name']} gained {xp} XP!")
                                self.display_image(selected['name'])
                                self.check_level_up(selected)
                                self.show_gamepad()
                            except Exception as e:
                                import traceback
                                self.log_msg('Error while applying XP:')
                                self.log_msg(traceback.format_exc())
                        return cb

                    options = []
                    for i, c in enumerate(self.creaturelist):
                        options.append((f"{c['name']} (XP: {c['xp']})", make_choice_cb(i, gainedxp)))
                    # mark study complete before showing choices
                    self.is_studying = False
                    self.show_options(options)
                except Exception:
                    import traceback
                    self.is_studying = False
                    self.log_msg('Error finishing study:')
                    self.log_msg(traceback.format_exc())

            # convert minutes to milliseconds (minutes * 60 seconds * 1000 ms)
            delay_ms = max(1, int(minutes * 60 * 1000))
            self.root.after(delay_ms, finish_study)
        except Exception:
            import traceback
            self.is_studying = False
            self.log_msg('Unexpected error in study:')
            self.log_msg(traceback.format_exc())

    def check_level_up(self, selected):
        while selected["xp"] >= selected["level"] * 20:
            selected["xp"] -= selected["level"] * 20
            selected["level"] += 1
            self.log_msg(f"{selected['name']} leveled up to {selected['level']}!")
            healthgain = random.randint(2, 5)
            attackgain = random.randint(1, 3)
            defensegain = random.randint(1, 3)
            speedgain = random.randint(1, 3)
            selected["health"] += healthgain
            selected["attack"] += attackgain
            selected["defense"] += defensegain
            selected["speed"] += speedgain
            self.log_msg(f"+{healthgain} HP  +{attackgain} ATK  +{defensegain} DEF  +{speedgain} SPD")
            # handle evolutions
            chain = self.evolutions.get(selected["base"])
            if chain and selected["level"] == 5 and selected["stage"] == 1:
                selected["stage"] = 2
                selected["name"] = chain[1]
                self.iscreatureevolved = True
                self.unlock_dex_entry(selected["name"])
                self.log_msg(f"{selected['name']} evolved to stage 2!")
                self.display_image(selected["name"])
            if chain and selected["level"] == 10 and selected["stage"] == 2:
                selected["stage"] = 3
                selected["name"] = chain[2]
                self.unlock_dex_entry(selected["name"])
                self.log_msg(f"{selected['name']} evolved to stage 3!")
                self.display_image(selected["name"])

    def show_gamepad(self):
        self.gamepad = True
        self.log_msg("GAMEPAD: Choose an action")
        options = [
            ("Train (Study)", self.show_study_prompt),
            ("Battle", self.show_battle_menu),
            ("Creature Dex", self.show_dex),
            ("Check Party", self.show_party),
            ("Save and Quit", self.save_and_quit),
        ]
        self.show_options(options)

    def show_party(self):
        if not self.creaturelist:
            self.log_msg("No creatures in your party.")
            return
        self.log_msg("Your creatures:")
        for c in self.creaturelist:
            self.log_msg(f"- {c['name']} (Lvl {c['level']}) XP:{c['xp']}")
        # Display image of the first creature in party
        if self.creaturelist:
            self.display_image(self.creaturelist[0]['name'])

    def show_battle_menu(self):
        if not self.creaturelist:
            self.log_msg("No creatures available. Get an egg first.")
            return
        # simple CPU opponent
        opponent = {"name": "Fuegarachnid", "health": 35, "attack": 12, "defense": 6, "speed": 2}
        self.log_msg("Pick a creature to battle:")
        def make_cb(i):
            def cb():
                self.start_battle(i, opponent.copy())
            return cb
        options = []
        for i, c in enumerate(self.creaturelist):
            options.append((f"{c['name']} (Lvl {c['level']})", make_cb(i)))
        self.show_options(options)

    def start_battle(self, player_idx, enemy):
        # initialize non-blocking battle state
        player = self.creaturelist[player_idx]
        self.battle = {
            'player_idx': player_idx,
            'player': player,
            'enemy': enemy,
            'player_hp': player['health'],
            'enemy_hp': enemy['health'],
            'atk_mult': 1.0,
            'def_bonus': 0,
            'spd_bonus': 0,
        }
        self.log_msg(f"Battle start: {player['name']} vs {enemy['name']}")
        self.log_msg(f"{player['name']}: {self.battle['player_hp']} HP | {enemy['name']}: {self.battle['enemy_hp']} HP")
        self.display_image(player['name'])
        self.show_battle_options()

    def show_battle_options(self):
        if not self.battle:
            return
        player = self.battle['player']
        # determine special name
        t = player.get('Type', '').lower()
        if t in ('fire', 'electric'):
            special = 'Charge'
        elif t in ('air', 'leaf'):
            special = 'Pace'
        elif t in ('rock', 'water'):
            special = 'Fortify'
        else:
            special = 'Special'

        def attack_cb():
            self.player_attack()

        def recover_cb():
            self.player_recover()

        def special_cb():
            self.player_special()

        self.show_options([
            ("Attack", attack_cb),
            ("Recover", recover_cb),
            (special, special_cb),
        ])

    def player_attack(self):
        b = self.battle
        player = b['player']
        enemy = b['enemy']
        damage = max(1, int(player['attack'] * b['atk_mult']) - enemy['defense'])
        b['enemy_hp'] -= damage
        self.log_msg(f"{player['name']} dealt {damage} damage")
        if b['enemy_hp'] <= 0:
            self.conclude_battle(win=True)
            return
        self.enemy_turn()

    def player_recover(self):
        b = self.battle
        player = b['player']
        healamount = int(player['health'] * 0.15)
        b['player_hp'] = min(player['health'], b['player_hp'] + healamount)
        self.log_msg(f"> {player['name']} healed for {healamount} HP (now {b['player_hp']})")
        self.enemy_turn()

    def player_special(self):
        b = self.battle
        player = b['player']
        t = player.get('Type', '').lower()
        if t in ('fire', 'electric'):
            b['atk_mult'] += 0.5
            self.log_msg(f"{player['name']}'s attack power rose")
        elif t in ('air', 'leaf'):
            b['spd_bonus'] += 5
            self.log_msg(f"{player['name']} has increased speed")
        elif t in ('rock', 'water'):
            b['def_bonus'] += 5
            self.log_msg(f"{player['name']}'s defense has increased")
        else:
            self.log_msg(f"{player['name']} used a special move but nothing happened.")
        self.enemy_turn()

    def enemy_turn(self):
        b = self.battle
        player = b['player']
        enemy = b['enemy']
        dodgechance = random.randint(1, 100)
        if dodgechance < (player.get('speed', 0) + b['spd_bonus']):
            self.log_msg(f"{enemy['name']} missed their attack!")
        else:
            enemydamage = max(1, enemy['attack'] - (player.get('defense', 0) + b['def_bonus']))
            b['player_hp'] -= enemydamage
            self.log_msg(f"> {enemy['name']} dealt {enemydamage} damage (you {b['player_hp']} HP left)")
        if b['player_hp'] <= 0:
            self.conclude_battle(win=False)
        else:
            # update status and continue
            self.log_msg(f"{player['name']}: {b['player_hp']} HP | {enemy['name']}: {b['enemy_hp']} HP")

    def conclude_battle(self, win: bool):
        b = self.battle
        if win:
            self.log_msg(f"{b['enemy']['name']} fainted!")
        else:
            self.log_msg(f"{b['player']['name']} fainted...")
        self.battle = None
        self.show_gamepad()

    def show_dex(self):
        self.log_msg("Creature Dex! Select an entry to view lore.")
        self.clear_buttons()
        # Scrollable frame for dex buttons
        canvas = tk.Canvas(self.buttons_frame, width=400, height=300)
        scrollbar = tk.Scrollbar(self.buttons_frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas)
        scroll_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        any_unlocked = False
        for entry_id in sorted(self.dex_entries.keys()):
            name, unlocked = self.dex_entries[entry_id]
            btn_text = f"{entry_id}) {name}"
            state = tk.NORMAL if unlocked else tk.DISABLED
            if unlocked:
                any_unlocked = True
            def make_cb(eid=entry_id, n=name):
                def cb():
                    lore = self.dex_lore.get(eid, "No lore available.")
                    self.log_msg(f"{n}: {lore}")
                    self.display_image(n)
                return cb
            b = tk.Button(scroll_frame, text=btn_text, width=40, command=make_cb(), state=state)
            b.grid(row=(entry_id-1)//2, column=(entry_id-1)%2, padx=4, pady=2, sticky="ew")
        if not any_unlocked:
            self.log_msg("Dex empty.")

    def save_and_quit(self):
        self.save_game()
        self.log_msg("Goodbye!")
        self.root.after(500, self.root.quit)


if __name__ == '__main__':
    root = tk.Tk()
    game = Game(root)
    root.mainloop()
