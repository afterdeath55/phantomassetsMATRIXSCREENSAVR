import pygame
import random
import sys
from pygame.locals import *

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (100, 100, 100)
YELLOW = (255, 255, 0)

# Game variables
class GameState:
    def __init__(self):
        self.day = 1
        self.cash = 2000
        self.bank = 0
        self.debt = 2000
        self.health = 100
        self.location = "Bronx"
        self.inventory = {
            "Weed": 0,
            "Cocaine": 0,
            "Heroin": 0,
            "Acid": 0,
            "Speed": 0,
            "Ludes": 0
        }
        self.prices = {}
        self.generate_prices()
        self.message = "Welcome to Dope Wars! Buy low, sell high!"
        self.game_over = False
        
    def generate_prices(self):
        for drug in self.inventory:
            self.prices[drug] = random.randint(10, 100)
            
    def update_prices(self):
        for drug in self.prices:
            change = random.randint(-10, 10)
            self.prices[drug] = max(5, self.prices[drug] + change)

# Create screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Dope Wars')
font = pygame.font.SysFont('Arial', 20)
title_font = pygame.font.SysFont('Arial', 32, bold=True)

# Create game state
game = GameState()

# Locations
locations = ["Bronx", "Brooklyn", "Queens", "Manhattan", "Staten Island"]

# Main game loop
clock = pygame.time.Clock()

def draw_game():
    screen.fill(BLACK)
    
    # Draw title
    title = title_font.render("DOPE WARS", True, YELLOW)
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 20))
    
    # Draw game info
    info_text = [
        f"Day: {game.day}",
        f"Cash: ${game.cash}",
        f"Bank: ${game.bank}",
        f"Debt: ${game.debt}",
        f"Health: {game.health}%",
        f"Location: {game.location}"
    ]
    
    for i, text in enumerate(info_text):
        text_surface = font.render(text, True, WHITE)
        screen.blit(text_surface, (20, 80 + i * 30))
    
    # Draw drug prices and inventory
    drugs = list(game.inventory.keys())
    y_pos = 250
    screen.blit(font.render("DRUG", True, WHITE), (20, y_pos))
    screen.blit(font.render("PRICE", True, WHITE), (200, y_pos))
    screen.blit(font.render("OWNED", True, WHITE), (350, y_pos))
    
    for i, drug in enumerate(drugs):
        y_pos = 280 + i * 30
        screen.blit(font.render(drug, True, WHITE), (20, y_pos))
        screen.blit(font.render(f"${game.prices[drug]}", True, GREEN), (200, y_pos))
        screen.blit(font.render(str(game.inventory[drug]), True, WHITE), (350, y_pos))
    
    # Draw locations
    y_pos = 250
    screen.blit(font.render("LOCATIONS", True, WHITE), (500, y_pos))
    for i, loc in enumerate(locations):
        color = BLUE if loc == game.location else WHITE
        screen.blit(font.render(loc, True, color), (500, 280 + i * 30))
    
    # Draw message
    message_surface = font.render(game.message, True, WHITE)
    screen.blit(message_surface, (20, SCREEN_HEIGHT - 60))
    
    # Draw commands
    commands = [
        "B [drug] [qty] - Buy",
        "S [drug] [qty] - Sell",
        "T [location] - Travel",
        "N - Next day",
        "D [amount] - Deposit",
        "W [amount] - Withdraw",
        "P - Pay debt",
        "Q - Quit"
    ]
    
    for i, cmd in enumerate(commands):
        screen.blit(font.render(cmd, True, GRAY), (500, 400 + i * 25))
    
    if game.game_over:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        
        game_over_text = title_font.render("GAME OVER", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                                    SCREEN_HEIGHT // 2 - 50))
        
        reason = font.render(game.message, True, WHITE)
        screen.blit(reason, (SCREEN_WIDTH // 2 - reason.get_width() // 2, 
                            SCREEN_HEIGHT // 2 + 10))
        
        restart = font.render("Press R to restart", True, GREEN)
        screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, 
                             SCREEN_HEIGHT // 2 + 60))

def handle_input():
    global game
    
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        
        if game.game_over and event.type == KEYDOWN and event.key == K_r:
            game = GameState()
            return
        
        if event.type == KEYDOWN and not game.game_over:
            if event.key == K_n:
                next_day()
            
            elif event.key == K_q:
                pygame.quit()
                sys.exit()
            
            elif event.key == K_p:
                pay_debt()
            
            elif event.unicode.lower() == 'b':
                game.message = "Enter: B [drug] [quantity]"
                pygame.display.update()
                command = get_text_input()
                process_buy(command)
            
            elif event.unicode.lower() == 's':
                game.message = "Enter: S [drug] [quantity]"
                pygame.display.update()
                command = get_text_input()
                process_sell(command)
            
            elif event.unicode.lower() == 't':
                game.message = "Enter: T [location]"
                pygame.display.update()
                command = get_text_input()
                process_travel(command)
            
            elif event.unicode.lower() == 'd':
                game.message = "Enter: D [amount]"
                pygame.display.update()
                command = get_text_input()
                process_deposit(command)
            
            elif event.unicode.lower() == 'w':
                game.message = "Enter: W [amount]"
                pygame.display.update()
                command = get_text_input()
                process_withdraw(command)

def get_text_input():
    input_text = ""
    input_active = True
    
    while input_active:
        for event in pygame.event.get():
            if event.type == KEYDOWN:
                if event.key == K_RETURN:
                    input_active = False
                elif event.key == K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    input_text += event.unicode
        
        # Redraw the screen with the input text
        draw_game()
        
        # Draw input box
        input_surface = font.render("> " + input_text, True, WHITE)
        pygame.draw.rect(screen, BLACK, (20, SCREEN_HEIGHT - 30, SCREEN_WIDTH - 40, 30))
        screen.blit(input_surface, (25, SCREEN_HEIGHT - 30))
        
        pygame.display.update()
        clock.tick(30)
    
    return input_text.strip()

def process_buy(command):
    parts = command.split()
    if len(parts) < 3:
        game.message = "Invalid command. Format: B [drug] [quantity]"
        return
    
    drug = parts[1].capitalize()
    try:
        quantity = int(parts[2])
    except ValueError:
        game.message = "Invalid quantity"
        return
    
    if drug not in game.inventory:
        game.message = "Invalid drug"
        return
    
    cost = game.prices[drug] * quantity
    if cost > game.cash:
        game.message = "Not enough cash"
        return
    
    game.cash -= cost
    game.inventory[drug] += quantity
    game.message = f"Bought {quantity} units of {drug} for ${cost}"

def process_sell(command):
    parts = command.split()
    if len(parts) < 3:
        game.message = "Invalid command. Format: S [drug] [quantity]"
        return
    
    drug = parts[1].capitalize()
    try:
        quantity = int(parts[2])
    except ValueError:
        game.message = "Invalid quantity"
        return
    
    if drug not in game.inventory:
        game.message = "Invalid drug"
        return
    
    if game.inventory[drug] < quantity:
        game.message = "Not enough inventory"
        return
    
    earnings = game.prices[drug] * quantity
    game.cash += earnings
    game.inventory[drug] -= quantity
    game.message = f"Sold {quantity} units of {drug} for ${earnings}"

def process_travel(command):
    parts = command.split()
    if len(parts) < 2:
        game.message = "Invalid command. Format: T [location]"
        return
    
    location = " ".join(parts[1:]).title()
    if location not in locations:
        game.message = "Invalid location"
        return
    
    if location == game.location:
        game.message = "You're already here"
        return
    
    # 20% chance of police encounter when traveling
    if random.random() < 0.2:
        police_encounter()
    
    game.location = location
    game.message = f"Traveled to {location}"
    game.day += 1
    game.update_prices()

def process_deposit(command):
    parts = command.split()
    if len(parts) < 2:
        game.message = "Invalid command. Format: D [amount]"
        return
    
    try:
        amount = int(parts[1])
    except ValueError:
        game.message = "Invalid amount"
        return
    
    if amount > game.cash:
        game.message = "Not enough cash"
        return
    
    game.cash -= amount
    game.bank += amount
    game.message = f"Deposited ${amount} to bank"

def process_withdraw(command):
    parts = command.split()
    if len(parts) < 2:
        game.message = "Invalid command. Format: W [amount]"
        return
    
    try:
        amount = int(parts[1])
    except ValueError:
        game.message = "Invalid amount"
        return
    
    if amount > game.bank:
        game.message = "Not enough money in bank"
        return
    
    game.cash += amount
    game.bank -= amount
    game.message = f"Withdrew ${amount} from bank"

def pay_debt():
    if game.cash <= 0:
        game.message = "No cash to pay debt"
        return
    
    payment = min(game.cash, game.debt)
    game.cash -= payment
    game.debt -= payment
    
    # Interest on remaining debt
    if game.debt > 0:
        game.debt = int(game.debt * 1.1)  # 10% interest
    
    game.message = f"Paid ${payment} towards debt"

def police_encounter():
    # Random chance of losing drugs or cash
    if random.random() < 0.5 and any(game.inventory.values()):
        # Lose some drugs
        non_zero_drugs = [drug for drug, qty in game.inventory.items() if qty > 0]
        if non_zero_drugs:
            drug = random.choice(non_zero_drugs)
            lost = random.randint(1, game.inventory[drug] // 2)
            game.inventory[drug] -= lost
            game.message = f"Police caught you! Lost {lost} units of {drug}"
    else:
        # Lose some cash
        lost = random.randint(0, game.cash // 2)
        game.cash -= lost
        game.message = f"Police caught you! Lost ${lost}"
    
    # Chance of getting wounded
    if random.random() < 0.3:
        damage = random.randint(10, 30)
        game.health -= damage
        game.message += f" and took {damage}% damage"
        
        if game.health <= 0:
            game.message = "You died in a police shootout!"
            game.game_over = True

def next_day():
    game.day += 1
    game.update_prices()
    
    # Interest on debt
    if game.debt > 0:
        game.debt = int(game.debt * 1.05)  # 5% interest per day
    
    # Random events
    if random.random() < 0.1:
        police_encounter()
    
    # Check for win condition
    if game.cash + game.bank >= 100000 and game.debt == 0:
        game.message = "You won! You made $100,000 and paid all your debts!"
        game.game_over = True
    
    # Check for loss condition
    if game.health <= 0:
        game.message = "You died! Game over."
        game.game_over = True

# Main game loop
running = True
while running:
    handle_input()
    draw_game()
    pygame.display.update()
    clock.tick(30)