import sys
from time import sleep


import pygame


from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien



class AlienInvasion:
    """Overall class to manage game assets and behavior."""


# Setup

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.settings.screen_width = self.screen.get_rect().width
        self.settings.screen_height = self.screen.get_rect().height
        pygame.display.set_caption("Alien Invasion")



        #Start the game in an inactive state.
        self.game_active = False




        # Create an instance to store game statistics,
        # and create a scoreboard.
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)


        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()
        
        # Set the background color.
        self.bg_color = self.settings.bg_color


        # Start Alien Invasion in an active state.
        self.game_active = False

        # Make a play button.
        self.play_button = Button(self, "Play")

        



# Main game loop

    def run_game(self):
        """Start the main loop for the game."""
        while True:
            self._check_events()
            
            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()

            self.update_screen()
            self.clock.tick(60)



# Event handling

    def _check_events(self):
        """Respond to keypresses and mouse events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)
    


    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks Play."""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            # Reset the game settings.
            self.settings.initialize_dynamic_settings()
            # Reset the game statistics.
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.sb.prep_high_score()
            self.game_active = True
            # Hide the mouse cursor.
            pygame.mouse.set_visible(False)


            # Get rid of any remaining aliens and bullets.
            self.aliens.empty()
            self.bullets.empty()    


            # Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()


            # Reset the level.
            self.stats.level = 1
            self.sb.prep_level()
 


    def _check_keydown_events(self, event):
        """Respond to keypresses."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()


    def _check_keyup_events(self, event):
        """Respond to key releases."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False




# Game objects creation

    def _fire_bullet(self):
        """Create a new bullet and add it to the bullets group."""           
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)



    def _create_alien(self, x, y):
        """Create an alien and place it in the fleet."""
        alien = Alien(self)
        alien.x = x
        alien.rect.x = x
        alien.rect.y = y
        self.aliens.add(alien)



    def _create_fleet(self):
        """Create a fleet of aliens."""
        # Create an alien and keep adding aliens until there's no room left.
        # Spacing between aliens is one alien width and one alien height.
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width

            # Finished a row; reset x position and increment y position.
            current_x = alien_width
            current_y += 2 * alien_height



    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1




# Updates

    def _update_bullets(self):
        """Update the positions of the bullets."""
        # Update bullet positions.
        self.bullets.update()   


        
        # Get rid of bullets that have disappeared.
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
 
        self._check_bullet_alien_collisions()




    def _check_bullet_alien_collisions(self):
        """Respond to bullet-alien collisions."""
        # Remove any bullets and aliensthat have collided.      
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)


        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
                self.sb.prep_score()
                self.sb.check_high_score()




        if not self.aliens:
            # Destroy existing bullets and create a new fleet.
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()


            # Increase level.
            self.stats.level += 1
            self.sb.prep_level()




    def _update_aliens(self):
        """Update the positions of the aliens."""
        # Update alien positions.
        self.aliens.update()

        # Check if any aliens have reached an edge.
        self._check_fleet_edges()

        # Check if any aliens have collided with the ship.
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self.stats.ships_left -= 1
            print("Ship hit by an alien!")
            sleep(1)

            self._ship_hit()    




    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        if self.stats.ships_left > 0:
            # Decrement ships_left, and update the scoreboard.
            self.stats.ships_left -= 1
            self.sb.prep_ships()

        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

            # Get rid of any remaining bullets and aliens.
            self.bullets.empty()
            self.aliens.empty()

            # Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()

            # Pause.
            sleep(0.5)

            



    # Look for aliens hitting the bottom of the screen.
        self._check_aliens_bottom()



    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        for alien in self.aliens.sprites():
             if alien.rect.bottom >= self.settings.screen_height:
                # Treat this the same as if the ship got hit.
                self._ship_hit()
                break


# Drawing

    def update_screen(self):
        """Update images on the screen, and flip to the new screen."""
        
        # Redraw the screen during each pass through the loop.
        self.screen.fill(self.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()    
        self.ship.blitme()
        self.aliens.draw(self.screen)


        # Draw the score information.
        self.sb.show_score()



        # Draw the play button if the game is inactive.
        if not self.game_active:
            self.play_button.draw_button()

        # Make the most recently drawn screen visible.
        pygame.display.flip()



if __name__ == '__main__':
    # Make a game instance, and run the game.
    ai = AlienInvasion()
    ai.run_game()


