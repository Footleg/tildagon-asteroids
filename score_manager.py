"""
# High Score Manager for vector graphics games.
#
# Copyright (C) 2026 Paul Fretwell - aka 'Footleg'
#
# Uses a complete alphabet of glyphs to display a high scores table with players names
# and provides an on screen name editor using direction keys so players can enter their
# initials or name against their score.
#
# Released under the [GPL-3.0 License](https://opensource.org/license/gpl-3.0).
"""
from apps.Footleg_tildagon_asteroids.vector_objs import Vector_Object, Obj_Types # type: ignore[import-not-found]
from apps.Footleg_tildagon_asteroids.glyphs import CHAR_PRESETS # type: ignore[import-not-found]

class Scores:
    """ Score tracking class with high score management and entry UI
    """

    def __init__(self, hardware, drawGlyphCallback, score_size, score_id, scoresfile):
        # Create hardware instances
        self.display = hardware
        self.timer = hardware.create_timer()

        # Screen Constants
        self.MAXSCREEN_X = int(hardware.width - 1)
        self.MAXSCREEN_Y = int(hardware.height - 1)
        self.SCALE       = int(1000)
        self.MAX_X = self.MAXSCREEN_X * self.SCALE # Calc. once as used a lot
        self.MAX_Y = self.MAXSCREEN_Y * self.SCALE # Calc. once as used a lot
        self.SCREEN_RADIUS = self.MAX_X // 2
        self.SCREEN_RADIUS_SQRD = self.SCREEN_RADIUS**2
        self.scoreTextSize = score_size
        self.scoresfile = scoresfile

        # Store drawing callback
        self._draw_glyph = drawGlyphCallback

        # Capture key constants used by the game
        self.KEY_LEFT = hardware.KEY_LEFT 
        self.KEY_RIGHT = hardware.KEY_RIGHT
        self.KEY_UP = hardware.KEY_UP 
        self.KEY_DOWN = hardware.KEY_DOWN
        self.KEY_START = hardware.KEY_START
        self.KEY_FIRE = hardware.KEY_FIRE
        self.KEY_RUN = hardware.KEY_RUN

        self.score_id = str(score_id)
        self.edit = False
        self.commitScore = False
        self.last_edit_tick = self.display.ticks_us()
        self.keys_up_since_tick = self.display.ticks_us()

        # Set name length and number of high scores to display based on screen size
        if self.MAXSCREEN_X < 319:
            self.name_length = 3
        elif self.MAXSCREEN_X < 639:
            self.name_length = 5
        else:
            self.name_length = 8
        if self.MAXSCREEN_Y < 439:
            self.num_names = 5
        elif self.MAXSCREEN_Y < 599:
            if hardware.circular:
                self.num_names = 6
            else:
                self.num_names = 8
        elif self.MAXSCREEN_Y < 799:
            self.num_names = 10
        elif self.MAXSCREEN_Y < 999:
            self.num_names = 12
        else:
            self.num_names = 16
        self.num_glyphs = len(CHAR_PRESETS)
        self.all_glyphs_dict = {}            # Dictionary of all text characters
        self.all_glyphs_list = []            # List of all text characters in order
        self.high_scorer_list = []           # Initials of highest score holder

        # Build list of glyph vectors for displaying scores
        for i in range(0, self.num_glyphs):
            if i < 26:
                # A-Z
                char = chr(65+i)
            elif i < 36:
                # 0-9
                char = chr(i+22)
            elif i == 37:
                char = ' '
            else:
                char = '-'
            self.all_glyphs_list.append(char)
            self.all_glyphs_dict[char] = Vector_Object(Obj_Types.NUMBER, CHAR_PRESETS[char], 0, 0, self.MAX_Y * 7 // 10, self.scoreTextSize, self.display.white, self.display.black)

        # Initialise high score table data
        self.highscore_edit_idx = 0
        self.char_edit_idx = 0
        self.high_scores = []
        self.high_score_names = []
        self.defaultName = []
        for j in range(self.name_length):
            self.defaultName.append(self.all_glyphs_list.index(' '))
        for i in range(self.num_names):
            name = []
            for j in range(self.name_length):
                name.append(self.all_glyphs_list.index('-'))
            self.high_score_names.append(name)
            self.high_scores.append(0)

        # Load scores if any
        self.load_high_scores(self.score_id)

    def highScoreEntry(self,score, yPos):
        # Score entry will get called every frame until it returns true to indicate that editing has finished
        editingDone = False
        if self.edit:
            # Already editing, render score editor
            self._draw_text_line(self.highscore_edit_idx, yPos*self.SCALE, self.display.white)
            didEdit = False
            ticksSinceEdit = self.display.ticks_diff(self.display.ticks_us(), self.last_edit_tick)
            # Check for keyboard inputs
            if self.display.is_key_held(self.KEY_START):
                # End editing 
                self.commitScore = True # Flag to end edit when key is released
            # Check if any edit key is held down
            elif self.display.is_key_held(self.KEY_UP) or self.display.is_key_held(self.KEY_DOWN) \
            or self.display.is_key_held(self.KEY_LEFT) or self.display.is_key_held(self.KEY_RIGHT) \
            or self.display.is_key_held(self.KEY_FIRE) or self.display.is_key_held(self.KEY_RUN):
                if self.display.ticks_diff(self.display.ticks_us(), self.keys_up_since_tick) < 1_000_000:
                    key_delay = 200_000
                else:
                    key_delay = 50_000
                
                if self.display.is_key_held(self.KEY_UP) and ticksSinceEdit > key_delay:
                    # Increase character index for score name position being edited
                    self.high_score_names[self.highscore_edit_idx][self.char_edit_idx] += 1
                    if self.high_score_names[self.highscore_edit_idx][self.char_edit_idx] >= self.num_glyphs:
                        self.high_score_names[self.highscore_edit_idx][self.char_edit_idx] = 0
                    didEdit = True
                elif self.display.is_key_held(self.KEY_DOWN) and ticksSinceEdit > key_delay:
                    # Increase character index for score name position being edited
                    self.high_score_names[self.highscore_edit_idx][self.char_edit_idx] -= 1
                    if self.high_score_names[self.highscore_edit_idx][self.char_edit_idx] < 0:
                        self.high_score_names[self.highscore_edit_idx][self.char_edit_idx] = self.num_glyphs - 1
                    didEdit = True
                elif (self.display.is_key_held(self.KEY_RIGHT) or self.display.is_key_held(self.KEY_RUN)) and ticksSinceEdit > key_delay:
                    # Move editing position one character to the right
                    self.char_edit_idx += 1
                    if self.char_edit_idx >= self.name_length:
                        self.char_edit_idx = 0
                    didEdit = True
                elif (self.display.is_key_held(self.KEY_LEFT) or self.display.is_key_held(self.KEY_FIRE)) and ticksSinceEdit > key_delay:
                    #  Move editing position one character to the left
                    self.char_edit_idx -= 1
                    if self.char_edit_idx < 0:
                        self.char_edit_idx = self.name_length - 1
                    didEdit = True
            else:
                # No edit keys held, so set last edit tick to allow another key press immediately
                self.last_edit_tick = self.display.ticks_us() - 200_000
                self.keys_up_since_tick = self.display.ticks_us()
                if self.commitScore:
                    editingDone = True
                    self.defaultName = self.high_score_names[self.highscore_edit_idx]
                    self.save_high_scores(self.score_id)
                    self.edit = False

            if didEdit:
                self.last_edit_tick = self.display.ticks_us()
            
        elif score > self.high_scores[len(self.high_scores)-1]:
            # New High Score
            self.commitScore = False 
            self.char_edit_idx = 0
            # Work out position to insert into table
            endidx = len(self.high_scores) - 1
            idx = endidx
            while idx >= 0 and score > self.high_scores[idx]:
                idx -= 1
            idx += 1
            # Move all the high scores and names below this position down one
            for i in range(endidx - idx):
                p = endidx - i
                self.high_scores[p] = self.high_scores[p - 1]
                self.high_score_names[p] = self.high_score_names[p - 1].copy()
            # Set new high score
            self.high_scores[idx] = score
            self.high_score_names[idx] = self.defaultName
            self.highscore_edit_idx = idx
            self.edit = True
        else:
            editingDone = True

        return editingDone

    def _draw_text_line(self, score_idx, y_pos, colour,msg=""):
        """ Show score with initials of high scorer, or text message if given """
        # Determine the number of characters
        if len(msg) > 0:
            # Text message
            chars = len(msg)
            score = -1
        else:
            # High score with name
            score = self.high_scores[score_idx]
            chars = len(str(self.high_scores[0]))
            chars += self.name_length + 1 # Score digits plus name chars and a space

        charSpacing = 30 * self.scoreTextSize
        x_pos = (self.MAX_X + 1 + chars * charSpacing - charSpacing) // 2

        # Render glyphs from right to left to enable score digits to be taken from smallest to largest
        for i in range(chars):
            idx = chars - 1 - i
            if score == -1:
                glyph_idx = self.all_glyphs_list.index(msg[idx])
                if glyph_idx < 0 or glyph_idx > len(self.all_glyphs_list)-2:
                    # Catch case msg uses glyph does not exist
                    glyph_idx = -1 # Use space if no glyph for character
            elif idx > self.name_length:
                # Render score digit (glyph index will equal value of digit)
                char = str(score % 10)
                glyph_idx = self.all_glyphs_list.index(char)
                score //= 10
            elif idx < self.name_length:
                # Render a letter from the name being edited
                glyph_idx = self.high_score_names[score_idx][idx]
                if glyph_idx < 0 or glyph_idx > len(self.all_glyphs_list)-1:
                    # Catch case score uses glyph does not exist
                    glyph_idx = len(self.all_glyphs_list) - 1
            else:
                # Skip for space
                glyph_idx = -1

            if glyph_idx >= 0:
                obj = self.all_glyphs_dict.get(self.all_glyphs_list[glyph_idx])
                if obj is not None:
                    obj.x = x_pos
                    obj.y = y_pos
                    if score != -1 and idx == self.char_edit_idx:
                        obj.colour = self.display.green
                    else:
                        obj.colour = colour
                    if self.edit and (idx == self.char_edit_idx or glyph_idx == len(self.all_glyphs_list) - 1):
                        # Wipe area of digit being edited before it is redrawn, and all spaces when editing
                        self.display.fill_rect((obj.x-charSpacing//2)//self.SCALE, (obj.y-charSpacing*5//7)//self.SCALE, charSpacing//self.SCALE, charSpacing*10//(7*self.SCALE), obj.back_colour)
                    # eraseLast won't work here as glyph is not the same value on each iteration so we can't 
                    # draw over itself in the old position to erase. Instead we need to blank the area of the digit if we want a clean background behind it
                    # Also we don't draw the space character glyph unless it is being edited
                    if glyph_idx+1 < len(CHAR_PRESETS) or idx == self.char_edit_idx:
                        self._draw_glyph(obj, False, eraseLast=False)

            x_pos -= charSpacing

    def show_highscores(self):
        """ Show table of high scores """
        self.char_edit_idx = self.name_length
        ySpacing = 50 * self.scoreTextSize
        y = (self.MAX_Y // 2) - (ySpacing * (self.num_names - 1) // 2)
        for i in range(self.num_names):
            self._draw_text_line(i, y, self.display.white)
            y += ySpacing

    def show_text(self, yPos, msg, colour):
        """ Draws text using glyphs at the y position given """
        self._draw_text_line(0, yPos*self.SCALE, colour, msg.upper())

    def _parse_high_score_entries(self, entries):
        """Validate and apply a list of {score, name} entry dicts."""
        scores = []
        names = []
        idx = 0
        for entry in entries:
            if not isinstance(entry, dict):
                return False
            score = entry.get("score")
            name_txt = entry.get("name")
            if name_txt is None or score is None:
                return False
            if isinstance(name_txt, list):
                name = name_txt
            else:
                # Convert text to list of glyph char indices
                name = []
                for char in name_txt:
                    name.append(self.all_glyphs_list.index(char))
            while len(name) > self.name_length:
                name.pop()
            while len(name) < self.name_length:
                name.append(self.num_glyphs - 1) # ' ' is last glyph
           
            if idx < self.num_names:
                scores.append(int(score))
                names.append([int(char) for char in name])
            idx += 1

        # In case loaded scored from file did not contain as many as game is expecting, add blanks
        while len(scores) < self.num_names:
            scores.append(0)
            names.append(self.high_score_names[len(names)])

        self.high_scores = scores
        self.high_score_names = names
        return True

    def load_high_scores(self, score_id):
        """Load a score set from a JSON file using its ID."""
        data = self.display.load_data(self.scoresfile, score_id)
        if data is None:
            print("No high scores file found.")
        else:
            score_data = data.get(str(score_id))
            if score_data is not None:
                if self._parse_high_score_entries(score_data) == False:
                    print("Failed to parse high scores data loaded from file.")

    def save_high_scores(self, score_id):
        """Save the current high scores to a JSON file under the given ID."""
        id_str = str(score_id)
        data = self.display.load_data(self.scoresfile, score_id)
        if data is None:
            data = {}
        else:
            data = data.copy()
            data.pop(id_str, None)

        # Convert names to strings
        scorer_names = []
        for name in self.high_score_names:
            scorer_name = ""
            for idx in name:
                char = self.all_glyphs_list[idx]
                scorer_name += char
            scorer_names.append(scorer_name)

        data[id_str] = [
            {"score": score, "name": name}
            for score, name in zip(self.high_scores, scorer_names)
        ]
        
        self.display.save_data(data, self.scoresfile, score_id)
