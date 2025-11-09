#
# I base the assumption that I do not need to check attribute type.
#
class Item:
    """
    Represents an item that can be found in rooms or carried by the player.
    """
    def __init__(self, name, description):
        self.name = name.lower()  # Avoid confusion between name
        self.description = description
    def __str__(self):
        return f"{self.name.capitalize()}: {self.description}"
    def __repr__(self):
        return f"Item('{self.name.capitalize()}','{self.description}')"

class Room:
    """
    Represents a location in the game world.
    Each room has a name, description, exits, items, and an optional access item.
    """
    def __init__(self, name, description, exits=None, items=None, access_item=None):
        self.name = name
        self.description = description
        self.exits = exits if exits is not None else {}  # {direction: 'room_name_str'}
        self.items = items if items is not None else []  # list of Item objects
        self.access_item = access_item  # name of item (str) required to enter
    def __str__(self):
        return self.name.capitalize()
    def __repr__(self):
        ret = f"Room('name:{self.name.capitalize()}',description:'{self.description}'"
        if self.exits:
            ret += f',\n\texits:{self.exits}'
        if self.items:
            ret += f',\n\titems:{self.items}'
        if self.access_item:
            ret += f',\n\taccess_item:{self.access_item}'
        ret += f'\n)'
        return f"Room('{self.name.capitalize()}','{self.description}')"
    def describe(self):
        """Prints the detailed description of the room, its exits, and items."""
        print(f"\n--- {self.name.upper()} ---")
        print(self.description)
        if self.items:
            print("\nYou see:")
            for item in self.items:
                print(f"  - {item}")
        else:
            print("\nThere are no items of interest here.")
        exit_descriptions = []
        for direction, room_name in self.exits.items():
            exit_descriptions.append(f"{direction.capitalize()} to the {room_name}")
        if exit_descriptions:
            print(f"\nExits: {',\n\t'.join(exit_descriptions)}")
        else:
            print("\nThere are no obvious exits from here. Quit the Game!")
    def add_item(self, item):
        """Adds an item object to the room."""
        self.items.append(item)
    def remove_item(self, item_name)->bool:
        """Removes an item from the room by its name (case-insensitive)."""
        original_count = len(self.items)
        self.items = [item for item in self.items if item.name.lower() != item_name.lower()]
        return original_count > len(self.items)  # Returns True if an item was removed
    def get_item(self, item_name)->Item:
        """Retrieves an item object from the room by its name (case-insensitive)."""
        for item in self.items:
            if item.name.lower() == item_name.lower():
                return item
        return None
    def can_enter(self, player_inventory_items):
        """
        Checks if the player can enter this room based on its access_item.
        player_inventory_items should be a list of Item objects from player's inventory.
        """
        if self.access_item is None:
            return True, None  # No item required, can enter
        for item in player_inventory_items:
            if item.name.lower() == self.access_item.lower():
                return True, None  # Player has the required item
        return False, f"You need the {self.access_item} to enter here."

class Player:
    """
    Represents the player character in the game.
    Manages player's current location and inventory.
    """
    def __init__(self, starting_room):
        self.current_room = starting_room
        self.inventory = []  # list of Item objects
    def move(self, new_room):
        """Changes the player's current room."""
        self.current_room = new_room
    def add_item(self, item):
        """Adds an item object to the player's inventory."""
        self.inventory.append(item)
        print(f"You picked up the {item.name.lower()}.")
    def remove_item(self, item_name)->bool:
        """Removes an item from the player's inventory by name (case-insensitive)."""
        original_count = len(self.inventory)
        self.inventory = [item for item in self.inventory if item.name.lower() != item_name.lower()]
        return original_count > len(self.inventory)
    def has_item(self, item_name):
        """Checks if the player has an item by its name (case-insensitive)."""
        for item in self.inventory:
            if item.name == item_name.lower(): # item.name.lower() at the creation of Item.
                return True
        return False
    def get_inventory_description(self):
        """Returns a string describing the player's current inventory."""
        if not self.inventory:
            return "Your inventory is empty."
        items_str = ",\n\t".join([item.name.capitalize() for item in self.inventory])
        return f"You are carrying: {items_str}."


class Game:
    """
    Manages the overall game state, rooms, player, and game mechanics.
    """
    def __init__(self):
        self.rooms = {}  # {room_name: Room_object}
        self.player = None
        self.treasure_item_name = "gem"
        self.treasure_room_name = "East Cellar"
        self.game_over = False
        self.setup_game()
    def setup_game(self):
        """Initializes all rooms and sets up the player."""
        self.__create_rooms()
        # Set player's starting room
        self.player = Player(self.rooms["Foyer"])
        print("Welcome to the Text Adventure Game!\nType 'help' for a list of commands.")
    def __create_rooms(self):
        """
        Creates all rooms in the game world and links their exits.
        This method is designed to be flexible for adding/modifying rooms.
        """
        # Define items that will be in the game
        key = Item("key", "A rusty old key.")
        torch = Item("torch", "A basic torch, useful in dark places.")
        book = Item("book", "An ancient, dusty tome.")
        apple = Item("apple", "A juicy red apple.")
        shovel = Item("shovel", "A sturdy shovel for digging.")
        gem = Item("gem", "A sparkling, priceless gem! This must be the treasure!")
        wine = Item("wine", "A wine bootle! This must be the treasure!")
        # Define rooms
        foyer = Room(
            name="Foyer",
            description="You are in a grand foyer of an old mansion. There's a dusty chandelier hanging overhead.",
            exits={"north": "Library", "east": "Kitchen"}
        )
        library = Room(
            name="Library",
            description="Shelves packed with ancient books line the walls of this quiet library.",
            exits={"south": "Foyer", "west": "Attic"},
            items=[book, key]  # Key is here!
        )
        kitchen = Room(
            name="Kitchen",
            description="A spacious kitchen with a large fireplace and cooking utensils.",
            exits={"west": "Foyer", "north": "Garden", "down": "Cellar"},
            items=[apple]
        )
        garden = Room(
            name="Garden",
            description="A beautiful, overgrown garden with a small, weathered shed.",
            exits={"south": "Kitchen"},
            items=[shovel]
        )
        attic = Room(
            name="Attic",
            description="A dusty attic, full of forgotten furniture and cobwebs.",
            exits={"east": "Library"},
            items=[torch]
        )
        cellar = Room(
            name="Cellar",
            description="It's pitch dark in here. You can barely see anything.",
            exits={"up": "Kitchen","east": "East Cellar"},
            access_item="torch",  # Requires torch to enter
            items=[wine]
        )
        cellar_east = Room(
            name="East Cellar",
            description="You've found it, the Treasure Room! A small chamber filled with sparkling gold and jewels! But you can only pick one time a Gem !",
            exits={"west": "Cellar"},  # Placeholder exit, player might not go back.
            access_item="key",  # Requires key to enter
            items=[gem]  # The treasure is here! But only one !
        )
        self.rooms[foyer.name] = foyer
        self.rooms[library.name] = library
        self.rooms[kitchen.name] = kitchen
        self.rooms[garden.name] = garden
        self.rooms[attic.name] = attic
        self.rooms[cellar.name] = cellar
        self.rooms[cellar_east.name] = cellar_east
    def display_current_room(self):
        """Displays the description of the player's current room."""
        self.player.current_room.describe()
    def go_command(self, direction):
        """
        Attempts to move the player in the specified direction.
        Checks for valid exits and required access items.
        """
        direction = direction.lower()
        current_room = self.player.current_room
        if direction in current_room.exits:
            next_room_name = current_room.exits[direction]
            next_room = self.rooms[next_room_name]
            can_enter, message = next_room.can_enter(self.player.inventory)
            if can_enter:
                self.player.move(next_room)
                self.display_current_room()
            else:
                print(message)
        else:
            print("You can't go that way.")
    def pickup_command(self, item_name):
        """
        Attempts to pick up an item from the current room.
        """
        current_room = self.player.current_room
        item_to_pickup = current_room.get_item(item_name)

        if item_to_pickup:
            self.player.add_item(item_to_pickup)
            current_room.remove_item(item_name)
            # Check for game end condition immediately after picking up an item
            if item_to_pickup.name == self.treasure_item_name and current_room.name == self.treasure_room_name:
                self.game_over = True
        else:
            print(f"I don't see a '{item_name}' here.")
    def inventory_command(self):
        """Displays the player's current inventory."""
        print(self.player.get_inventory_description())
    def look_command(self):
        """ Displays the current room's description."""
        self.display_current_room()
    def use_command(self, item_name):
        """
        Handles the 'use' command. For this game, it primarily checks
        if the item is in inventory and provides a simple message.
        More complex item interactions could be added here.
        """
        if self.player.has_item(item_name):
            # For simplicity, 'use' doesn't remove items or trigger complex events
            # unless specifically coded (e.g., if using a shovel led to finding an item)
            if item_name.lower() == "torch" :
                if self.player.current_room.name == "Cellar" :
                    print("The torch illuminates the dark cellar, revealing spins.")
                elif self.player.current_room.name == "East Cellar" :
                    print("The torch illuminates the dark cellar, revealing the treasure at the moment.")
                else :
                    print("You do not need the torch here, there is daylight.")
            elif item_name.lower() == "key" :
                if self.player.current_room.name == "Cellar" :
                    print("You open the east cellar door.")
                elif self.player.current_room.name == "East Cellar":
                    print("And now you are locked!")
                else :
                    print("Key is usefulness here.")
            elif item_name.lower() == "book" :
                print("You read it was a long long long time ago...")
            elif item_name.lower() == "apple":
                print("You eat the apple.")
                self.player.remove_item("apple")
            elif item_name.lower() == "wine":
                print("You drink the vin.")
                self.player.remove_item("wine")
            elif item_name.lower() == "shovel":
                if self.player.current_room.name == "Garden" :
                    print("You do not kill anybody !")
                else :
                    print(f"What the hell do you want to do with a shovel in the {self.player.current_room.name}")
            else :
                print(f"You use the {item_name}. It doesn't seem to do anything special right now.")
        else:
            print(f"You don't have a '{item_name}' to use.")

    def help_command(self):
        """Displays a list of available commands and their explanations."""
        print("\n--- Available Commands ---")
        print("  go <direction>  - Move in the specified direction (e.g., 'go north', 'go down').")
        print("  look            - Re-examine your current surroundings.")
        print("  pickup <item>   - Pick up an item from the room (e.g., 'pickup key').")
        print("  inventory       - Check what items you are carrying.")
        print("  use <item>      - Attempt to use an item from your inventory.")
        print("  help            - Display this list of commands.")
        print("  quit            - Exit the game.")
        print("--------------------------")

    def handle_command(self, command_line):
        """Parses player input and calls the appropriate command function."""
        parts = command_line.lower().split(maxsplit=1)
        if not parts:
            return

        command = parts[0]
        arg = parts[1] if len(parts) > 1 else None

        if command == "quit":
            self.game_over = True
            print("Exiting game. Goodbye!")
        elif command == "go":
            if arg:
                self.go_command(arg)
            else:
                print("Go where? Please specify a direction (e.g., 'go north').")
        elif command == "pickup":
            if arg:
                self.pickup_command(arg)
            else:
                print("Pick up what? Please specify an item (e.g., 'pickup key').")
        elif command == "inventory":
            self.inventory_command()
        elif command == "look":
            self.look_command()
        elif command == "use":
            if arg:
                self.use_command(arg)
            else:
                print("Use what? Please specify an item (e.g., 'use torch').")
        elif command == "help":
            self.help_command()
        else:
            print("I don't understand that command. Type 'help' for a list of commands.")

    def main_loop(self):
        """The main game loop where player interacts with the game."""
        self.display_current_room()
        while not self.game_over:
            command_line = input("\n> ").strip()
            if not command_line:
                continue
            self.handle_command(command_line)
            if self.game_over:
                # Check for game over specifically after handling command
                # This ensures the congratulatory message is printed after the pickup message
                if self.player.has_item(
                        self.treasure_item_name) and self.player.current_room.name == self.treasure_room_name:
                    print("\n***************************************************")
                    print("CONGRATULATIONS! You found the priceless gem!")
                    print("You have successfully completed your adventure!")
                    print("***************************************************")
                else:
                    print("Thanks for playing!")  # For 'quit' command
# --- Game Start ---
if __name__ == "__main__":
    game = Game()
    game.main_loop()
