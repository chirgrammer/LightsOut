# Class creating the GUI for the Lights Out Game
from Lights_Out_Color_Schemes import *
from Lights_Out_Board import *
from MatrixRing import *
from PrimeField import *
from IntegerTools import *
from LightBoardStatistics import *
import tkinter
import random


class MainMenuWindow(tkinter.Tk):
    def __init__(self, lightboarddata=None, lightboardtheme=None):
        super().__init__()

        if lightboarddata is None:
            self.lightboarddata = LightBoardAttributes()
        else:
            self.lightboarddata = lightboarddata
        if lightboardtheme is None:
            self.lightboardtheme = LightsOutTheme(num_colors=self.lightboarddata.num_states)
        else:
            self.lightboardtheme = lightboardtheme

        # Config variables for brevity
        mmwbg = self.lightboardtheme.themebackgroundconfig.get("bg")
        mmwpadx = self.lightboardtheme.themebackgroundconfig.get("mmpadx")
        mmwpady = self.lightboardtheme.themebackgroundconfig.get("pady")

        self.config(background=mmwbg)

        # Creates a frame for the title
        mmtitleframe = Frame(self, bg=mmwbg, bd=5, relief=SUNKEN)
        mmtitleframe.grid(row=0, column=0, padx=mmwpadx, pady=mmwpady)

        # Commands for main menu buttons:
        def start():
            gamewindow = GameWindow(master=self,
                                    lightboarddata=self.lightboarddata,
                                    lightboardtheme=self.lightboardtheme)
            self.withdraw()
            gamewindow.mainloop()

        def settings():
            settingswindow = SettingsWindow(master=self,
                                            lightboarddata=self.lightboarddata,
                                            lightboardtheme=self.lightboardtheme)
            self.withdraw()
            settingswindow.mainloop()

        # Creates a frame for the main menu buttons
        mmbuttonframe = Frame(self, bg=mmwbg)
        mmbuttonframe.grid(row=1, column=0)

        # Label for title of game with large font
        mmtitle = self.lightboardtheme.themelabel(parent=mmtitleframe, t="Lights Out", size="l")
        mmtitle.config(bd=0, relief=FLAT)
        mmtitle.grid(row=0, column=0)

        mmstart = self.lightboardtheme.themebutton(parent=mmbuttonframe, t="Play", c=start)
        mmstart.grid(row=0, column=0, padx=mmwpadx, pady=mmwpady)

        mmsettings = self.lightboardtheme.themebutton(parent=mmbuttonframe, t="Game Settings", c=settings)
        mmsettings.grid(row=1, column=0, padx=mmwpadx, pady=mmwpady)

        mmquit = self.lightboardtheme.themebutton(parent=mmbuttonframe, t="Quit", c=quit)
        mmquit.grid(row=2, column=0, padx=mmwpadx, pady=mmwpady)


class GameWindow(tkinter.Toplevel):
    def __init__(self, master, lightboarddata, lightboardtheme):
        # Assign instance variables
        super().__init__(master)
        self.lightboarddata = lightboarddata
        self.lightboardtheme = lightboardtheme

        self.nummoves = 0
        self.showsolution = False
        self.modifiedlightboardstates = lightboarddata.board_states.copymatrix()
        self.modifiedlightboardsolution = lightboarddata.board_statistics.board_solution.copymatrix()

        # Config variables for brevity
        gwbg = self.lightboardtheme.themebackgroundconfig.get("bg")
        gwbpadx = self.lightboardtheme.themebackgroundconfig.get("owpadx")
        gwbpady = self.lightboardtheme.themebackgroundconfig.get("pady")
        gwwpadx = self.lightboardtheme.themewidgetconfig.get("padx")
        gwwpady = self.lightboardtheme.themewidgetconfig.get("pady")

        self.config(bg=gwbg)

        # Frame containing all the lights
        gwlightsframe = Frame(self, bg=gwbg, padx=gwbpadx, pady=gwbpady)
        gwlightsframe.grid(row=0, column=0, sticky="NS")

        # Creating the buttons for the lights out grid
        gwlightgrid = []  # 2D List containing all the buttons
        for r in range(self.lightboarddata.num_rows):
            gwlightgrid.append([])
            for c in range(self.lightboarddata.num_cols):
                gwlightgrid[r].append(self.lightboardtheme.themelightbutton(parent=gwlightsframe,
                                                                            bg=self.lightboardtheme.lightcolors[
                                                                                self.lightboarddata.board_states.entries[
                                                                                    r][c]]))

        # Command to check if game is won abd creates a game won window if the game was won
        def isgamewon():
            brddata = self.lightboarddata
            if Matrix.equals(brddata.board_states, Matrix.const(brddata.num_rows, brddata.num_cols, brddata.field, 0)):
                gamewonwindow = GameWonWindow(master=self)
                gamewonwindow.grab_set()

        # Command to update colors of lights
        def updatelights():
            brddata = self.lightboarddata
            gmovescountlabel["text"] = f"Moves: {self.nummoves}"
            for i in range(brddata.num_rows):
                for j in range(brddata.num_cols):
                    gwlightgrid[i][j].configure(
                        bg=self.lightboardtheme.lightcolors[self.modifiedlightboardstates.entries[i][j]])
                    if self.modifiedlightboardsolution.entries[i][j] != 0 and self.showsolution:
                        gwlightgrid[i][j].configure(
                            bg=self.lightboardtheme.solcolors[self.modifiedlightboardsolution.entries[i][j]])

        # Command which is assigned to each light in the board of lights:
        def updategamestates(r, c):
            def changegamestates():
                self.nummoves += 1
                self.modifiedlightboardstates = Matrix.add(self.modifiedlightboardstates,
                                                           self.lightboarddata.board_rule[r][c])
                self.modifiedlightboardsolution.entries[r][c] = self.modifiedlightboardsolution.field.add(
                    self.modifiedlightboardsolution.entries[r][c], -1)
                updatelights()

            return changegamestates

        # Assigns commands to each button in the board of lights
        for r in range(self.lightboarddata.num_rows):
            for c in range(self.lightboarddata.num_cols):
                gwlightgrid[r][c]["command"] = updategamestates(r, c)
                gwlightgrid[r][c].grid(row=r, column=c)

        # Commands for buttons in game menu
        def restart():  # Restarts game to original states
            self.nummoves = 0
            self.modifiedlightboardstates = self.lightboarddata.board_states.copymatrix()
            self.modifiedlightboardsolution = self.lightboarddata.board_statistics.board_solution.copymatrix()
            updatelights()  # Changes colors of lights to original colors

        def randomize():
            numrows = self.lightboarddata.num_rows
            numcols = self.lightboarddata.num_cols
            numstates = self.lightboarddata.num_states
            field = self.lightboarddata.board_states.field
            self.modifiedlightboardstates = Matrix.const(numrows, numcols, field, 0)
            self.modifiedlightboardsolution = Matrix.const(numrows, numcols, field, 0)
            for i in range(numrows):
                for j in range(numcols):
                    randomint = random.randint(0, numstates - 1)
                    if randomint != 0:
                        self.modifiedlightboardstates = Matrix.add(self.modifiedlightboardstates,
                                                                   Matrix.scale(self.lightboarddata.board_rule[i][j],
                                                                                randomint))
                        self.modifiedlightboardsolution.entries[i][j] = field.addinv(randomint)
            self.nummoves = 0
            updatelights()

        def showsolution():
            self.showsolution = not self.showsolution
            if self.showsolution:
                gshowsolutionbutton.configure(text="Hide Solution")
            else:
                gshowsolutionbutton.configure(text="Show Solution")
            updatelights()

        def returntomenu():
            self.destroy()
            self.master.deiconify()

        def viewstatistics():
            statisticswindow = StatisticsWindow(master=self)
            statisticswindow.mainloop()

        # Frame containing game menu and number of moves
        gwmenuframe = Frame(self, bg=gwbg, padx=gwbpadx, pady=gwbpady)
        gwmenuframe.grid(row=0, column=1, sticky="NS")

        # Label displaying number of moves player has performed
        gmovescountlabel = self.lightboardtheme.themelabel(parent=gwmenuframe, t=f"Moves: {self.nummoves}")
        gmovescountlabel.grid(row=0, column=0, padx=gwwpadx, pady=gwwpady)

        # Button allowing player to randomize the board
        grandomizebutton = self.lightboardtheme.themebutton(parent=gwmenuframe, t="Randomize Board", c=randomize)
        grandomizebutton.grid(row=1, column=0, padx=gwwpadx, pady=gwwpady)

        # Button allowing player to restart the game
        grestartbutton = self.lightboardtheme.themebutton(parent=gwmenuframe, t="Restart Game", c=restart)
        grestartbutton.grid(row=2, column=0, padx=gwwpadx, pady=gwwpady)

        # Button allowing player to view the solution
        gshowsolutionbutton = self.lightboardtheme.themebutton(parent=gwmenuframe, t="Show Solution", c=showsolution)
        gshowsolutionbutton.grid(row=3, column=0, padx=gwwpadx, pady=gwwpady)

        # Button allowing player to return to main menu
        greturntomenubutton = self.lightboardtheme.themebutton(parent=gwmenuframe, t="Return to Menu", c=returntomenu)
        greturntomenubutton.grid(row=4, column=0, padx=gwwpadx, pady=gwwpady)

        # Button allowing player view the statistics of the current configuration
        greturntomenubutton = self.lightboardtheme.themebutton(parent=gwmenuframe, t="View Statistics",
                                                               c=viewstatistics)
        greturntomenubutton.grid(row=5, column=0, padx=gwwpadx, pady=gwwpady)

        # Button allowing player to quit the game
        gquitbutton = self.lightboardtheme.themebutton(parent=gwmenuframe, t="Quit Game", c=quit)
        gquitbutton.grid(row=6, column=0, padx=gwwpadx, pady=gwwpady)


class StatisticsWindow(tkinter.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.lightboardtheme = master.lightboardtheme
        swbg = self.lightboardtheme.themebackgroundconfig.get("bg")
        swbpadx = self.lightboardtheme.themebackgroundconfig.get("owpadx")
        swbpady = self.lightboardtheme.themebackgroundconfig.get("pady")
        swwpadx = self.lightboardtheme.themewidgetconfig.get("padx")
        swwpady = self.lightboardtheme.themewidgetconfig.get("pady")

        self.config(bg=swbg)
        # Frame for statistics window containing the title of the window
        swtitleframe = Frame(self, bg=swbg, bd=5, relief=SUNKEN)
        swtitleframe.grid(row=0, column=0, padx=swbpadx, pady=swbpady)

        # Label containing the title of the window
        swtitle = self.lightboardtheme.themelabel(parent=swtitleframe, t="Statistics", size="l")
        swtitle.config(bd=0, relief=FLAT)
        swtitle.grid(row=0, column=0)

        # Frame for settings window containing all widgets of the window
        swstatisticsframe = Frame(self, bg=swbg, padx=swbpadx, pady=swbpady)
        swstatisticsframe.grid(row=1, column=0)

        # Label stating that the entry to the right indicates the number of rows requested
        swnullranklabel = self.lightboardtheme.themelabel(parent=swstatisticsframe, t="Null rank:")
        swnullranklabel.grid(row=0, column=0, padx=swwpadx, pady=swwpady)

        # Entry box allowing player to input the number of rows wanted
        swnullrankdata = self.lightboardtheme.themelabel(parent=swstatisticsframe,
                                                         t=f"{self.master.lightboarddata.board_statistics.null_rank}")
        swnullrankdata.grid(row=0, column=1, padx=swwpadx, pady=swwpady)

        # Label stating that the entry to the right indicates the number of columns requested
        swruleranklabel = self.lightboardtheme.themelabel(parent=swstatisticsframe, t="Rule rank:")
        swruleranklabel.grid(row=1, column=0, padx=swwpadx, pady=swwpady)

        # Entry box allowing player to input the number of columns wanted
        swrulerankdata = self.lightboardtheme.themelabel(parent=swstatisticsframe,
                                                         t=f"{self.master.lightboarddata.board_statistics.rule_rank}")
        swrulerankdata.grid(row=1, column=1, padx=swwpadx, pady=swwpady)

        # Frame containing options for game won window
        swbuttonsframe = Frame(self, bg=swbg, padx=swbpadx, pady=swbpady)
        swbuttonsframe.grid(row=2, column=0, sticky="EW")

        # Button allowing player to return to main menu
        swclosebutton = self.lightboardtheme.themebutton(parent=swbuttonsframe, t="Close", c=lambda: self.destroy())
        swclosebutton.grid(row=0, column=0, pady=swwpady, sticky="NS")


class SettingsWindow(tkinter.Toplevel):
    def __init__(self, master, lightboarddata, lightboardtheme):
        # Assign instance variables
        super().__init__(master)
        self.lightboarddata = lightboarddata
        self.newlightboarddata = lightboarddata.copylightboardattributes()
        self.lightboardtheme = lightboardtheme
        self.errormessage = ""

        # Config variables for readability
        swbg = self.lightboardtheme.themebackgroundconfig.get("bg")
        swbpadx = self.lightboardtheme.themebackgroundconfig.get("owpadx")
        swbpady = self.lightboardtheme.themebackgroundconfig.get("pady")
        swwpadx = self.lightboardtheme.themewidgetconfig.get("padx")
        swwpady = self.lightboardtheme.themewidgetconfig.get("pady")

        self.config(bg=swbg)
        # Frame for settings window containing the title of the window
        swtitleframe = Frame(self, bg=swbg, bd=5, relief=SUNKEN)
        swtitleframe.grid(row=0, column=0, padx=swbpadx, pady=swbpady)

        # Label containing the title of the window
        swtitle = self.lightboardtheme.themelabel(parent=swtitleframe, t="Settings", size="l")
        swtitle.config(bd=0, relief=FLAT)
        swtitle.grid(row=0, column=0)

        # Commands which use the logger to check whether dimensions / rules are valid.
        # If not, an error window is created to warn the player of their foolishness

        def checkdimensions():
            isvalid = True
            self.errormessage = ""
            if not smrowentry.get().isdigit():
                self.errormessage += "Please enter a positive integer number of rows \n\n"
                isvalid = False
            else:
                self.newlightboarddata.num_rows = int(smrowentry.get())

            if not smcolentry.get().isdigit():
                self.errormessage += "Please enter a positive integer number of columns \n\n"
                isvalid = False
            else:
                self.newlightboarddata.num_cols = int(smcolentry.get())

            if smstatesentry.get().isdigit():
                if not isprime(self.lightboarddata.num_states):
                    self.errormessage += "Please enter a prime number of states \n\n"
                    isvalid = False
                else:
                    newnumstates = int(smstatesentry.get())
                    self.newlightboarddata.num_states = newnumstates
                    self.lightboardtheme = LightsOutTheme(num_colors=newnumstates)
            else:
                self.errormessage += "Please enter an integral prime number of states \n\n"
                isvalid = False

            if isvalid:
                return True
            else:
                errorwindow = ErrorWindow(master=self, errormsg=self.errormessage)
                errorwindow.grab_set()
                return False

        def checkforgame():
            isvalid = checkdimensions()
            if isvalid:
                numrows = self.newlightboarddata.num_rows
                numcols = self.newlightboarddata.num_cols
                numstates = self.newlightboarddata.num_states
                boardstates = self.newlightboarddata.board_states
                rulestates = self.newlightboarddata.board_rule[0][0]
                if boardstates.rows != numrows or boardstates.cols != numcols or boardstates.field.prime != numstates:
                    self.errormessage += "Please check that the dimensions and states of the board match with your initial specifications \n\n"
                    isvalid = False
                if rulestates.rows != numrows or rulestates.cols != numcols or rulestates.field.prime != numstates:
                    self.errormessage += "Please check that the dimensions and states of the rules match with your initial specifications \n\n"
                    isvalid = False
                # If we have reached this point, the dimensions and states are valid across rules and states.
                # Hence, we now check whether the board has a solution.
                if isvalid:
                    self.newlightboarddata.board_statistics = BoardStatistics(num_rows=self.newlightboarddata.num_rows,
                                                                              num_cols=self.newlightboarddata.num_cols,
                                                                              board_states=self.newlightboarddata.board_states,
                                                                              board_rule=self.newlightboarddata.board_rule)
                    if self.newlightboarddata.board_statistics.board_solution is None:
                        isvalid = False
                        self.errormessage += "Your board does not have a solution! Please try again with different settings\n\n"
            if isvalid:
                return True
            else:
                errorwindow = ErrorWindow(master=self, errormsg=self.errormessage)
                errorwindow.grab_set()
                return False

        # Commands for buttons in settings window

        def editalllightrules():
            checkdim = checkdimensions()
            if checkdim:
                copyrulewindow = CopyRuleWindow(master=self)
                copyrulewindow.grab_set()

        def editeachlightrule():
            checkdim = checkdimensions()
            if checkdim:
                individualrulewindow = IndividualRuleWindow(master=self)
                individualrulewindow.grab_set()

        def changestartingboard():
            checkdim = checkdimensions()
            if checkdim:
                setboardwindow = SetBoardWindow(master=self)
                setboardwindow.grab_set()

        def applydefaults():
            checkdim = checkdimensions()
            if checkdim:
                self.newlightboarddata.board_rule = LightBoardAttributes.defaultrule(self.newlightboarddata.num_rows,
                                                                                     self.newlightboarddata.num_cols,
                                                                                     PrimeField(
                                                                                         self.newlightboarddata.num_states))
                self.newlightboarddata.board_states = Matrix.const(self.newlightboarddata.num_rows,
                                                                   self.newlightboarddata.num_cols,
                                                                   PrimeField(self.newlightboarddata.num_states),
                                                                   self.newlightboarddata.num_states - 1)

        def returntomenu():
            checkgame = checkforgame()
            if checkgame:
                self.master.lightboarddata = self.newlightboarddata
                self.master.lightboardtheme = LightsOutTheme(num_colors=self.newlightboarddata.num_states)
                self.destroy()
                self.master.deiconify()

        # Frame for settings window containing all widgets of the window
        swsettingsframe = Frame(self, bg=swbg, padx=swbpadx, pady=swbpady)
        swsettingsframe.grid(row=1, column=0)

        # Label stating that the entry to the right indicates the number of rows requested
        smrowlabel = self.lightboardtheme.themelabel(parent=swsettingsframe, t="Number of rows")
        smrowlabel.grid(row=0, column=0, padx=swwpadx, pady=swwpady)

        # Entry box allowing player to input the number of rows wanted
        smrowentry = self.lightboardtheme.themeentry(parent=swsettingsframe)
        smrowentry.insert(0, f"{self.master.lightboarddata.num_rows}")
        smrowentry.grid(row=0, column=1, padx=swwpadx, pady=swwpady)

        # Label stating that the entry to the right indicates the number of columns requested
        smcollabel = self.lightboardtheme.themelabel(parent=swsettingsframe, t="Number of columns")
        smcollabel.grid(row=1, column=0, padx=swwpadx, pady=swwpady)

        # Entry box allowing player to input the number of columns wanted
        smcolentry = self.lightboardtheme.themeentry(parent=swsettingsframe)
        smcolentry.insert(0, f"{self.master.lightboarddata.num_cols}")
        smcolentry.grid(row=1, column=1, padx=swwpadx, pady=swwpady)

        # Label stating that the entry to the right indicates the number of states requested
        smstateslabel = self.lightboardtheme.themelabel(parent=swsettingsframe, t="Number of states")
        smstateslabel.grid(row=2, column=0, padx=swwpadx, pady=swwpady)

        # Entry box allowing player to input the number of states wanted
        smstatesentry = self.lightboardtheme.themeentry(parent=swsettingsframe)
        smstatesentry.insert(0, f"{self.master.lightboarddata.num_states}")
        smstatesentry.grid(row=2, column=1, padx=swwpadx, pady=swwpady)

        # Button allowing player to edit the rule of the game by specifying a rule to be copied to all lights
        # via the default copy rule function.
        smeditallrulesbutton = self.lightboardtheme.themebutton(parent=swsettingsframe, t="Edit all light rules",
                                                                c=editalllightrules)
        smeditallrulesbutton.grid(row=3, column=0, padx=swwpadx, pady=swwpady)

        # Button allowing player to edit each light's rule individually
        smediteachrulebutton = self.lightboardtheme.themebutton(parent=swsettingsframe, t="Edit each light rule",
                                                                c=editeachlightrule)
        smediteachrulebutton.grid(row=3, column=1, padx=swwpadx, pady=swwpady)

        # Button allowing player to change the starting board
        smchangeboardbutton = self.lightboardtheme.themebutton(parent=swsettingsframe, t="Change board",
                                                               c=changestartingboard)
        smchangeboardbutton.grid(row=4, column=0, padx=swwpadx, pady=swwpady)

        # Button allowing player to apply default rule to board
        smediteachrulebutton = self.lightboardtheme.themebutton(parent=swsettingsframe, t="Apply defaults",
                                                                c=applydefaults)
        smediteachrulebutton.grid(row=4, column=1, padx=swwpadx, pady=swwpady)

        # Button saving player's settings and closing settings window
        smreturnbutton = self.lightboardtheme.themebutton(parent=swsettingsframe, t="Return to menu", c=returntomenu)
        smreturnbutton.grid(row=5, column=0, padx=swwpadx, pady=swwpady)

        # Button allowing player to quit the game
        smquitbutton = self.lightboardtheme.themebutton(parent=swsettingsframe, t="Quit", c=quit)
        smquitbutton.grid(row=5, column=1, padx=swwpadx, pady=swwpady)


class ErrorWindow(tkinter.Toplevel):
    def __init__(self, master, errormsg):
        super().__init__(master)
        self.errormsg = errormsg

        # Config variables for readability
        errortheme = self.master.lightboardtheme
        ebg = errortheme.themebackgroundconfig.get("bg")
        ebpadx = errortheme.themebackgroundconfig.get("owpadx")
        ebpady = errortheme.themebackgroundconfig.get("pady")
        ewpadx = errortheme.themewidgetconfig.get("padx")
        ewpady = errortheme.themewidgetconfig.get("pady")

        self.config(bg=ebg)
        # Frame for error window containing the title of the window
        etitleframe = Frame(self, bg=ebg, bd=5, relief=SUNKEN)
        etitleframe.grid(row=0, column=0, padx=ebpadx, pady=ebpady)

        # Label containing the title of the window
        etitle = errortheme.themelabel(parent=etitleframe, t="Error!", size="l")
        etitle.config(bd=0, relief=FLAT)
        etitle.grid(row=0, column=0)

        # Frame containing the error message and exit button
        emessageframe = Frame(self, bg=ebg, padx=ebpadx, pady=ebpady)
        emessageframe.grid(row=1, column=0, sticky="EW")

        # Textbox containing the error message and exit button
        emessagetext = errortheme.themetextbox(parent=emessageframe)
        emessagetext.grid(row=0, column=0, pady=ewpady, sticky="NS")
        self.errormsg = "Your parameters have the following issues:\n\n" + self.errormsg
        emessagetext.insert(tkinter.END, self.errormsg)

        # Commands for buttons below:
        # Button allowing player to exit the error window
        emessagebutton = errortheme.themebutton(parent=emessageframe, t="Exit", c=lambda: self.destroy())
        emessagebutton.grid(row=1, column=0, pady=ewpady, sticky="NS")


class GameWonWindow(tkinter.Toplevel):
    def __init__(self, master):
        super().__init__(master)

        # Config variables for readability
        gamewontheme = self.master.lightboardtheme
        gwbg = gamewontheme.themebackgroundconfig.get("bg")
        gwbpadx = gamewontheme.themebackgroundconfig.get("owpadx")
        gwbpady = gamewontheme.themebackgroundconfig.get("pady")
        gwwpadx = gamewontheme.themewidgetconfig.get("padx")
        gwwpady = gamewontheme.themewidgetconfig.get("pady")

        self.config(bg=gwbg)
        # Frame for game won window
        gwtitleframe = Frame(self, bg=gwbg, bd=5, relief=SUNKEN)
        gwtitleframe.grid(row=0, column=0, padx=gwbpadx, pady=gwbpady)

        # Label containing the title of the window
        gwtitle = gamewontheme.themelabel(parent=gwtitleframe, t="You won!", size="l")
        gwtitle.config(bd=0, relief=FLAT)
        gwtitle.grid(row=0, column=0)

        # Frame containing the error message and exit button
        gwmessageframe = Frame(self, bg=gwbg, padx=gwbpadx, pady=gwbpady)
        gwmessageframe.grid(row=1, column=0, sticky="EW")

        # Textbox containing the error message and exit button
        gwmessagetext = gamewontheme.themetextbox(parent=gwmessageframe)
        gwmessagetext.grid(row=0, column=0, pady=gwwpady, sticky="NS")
        gwmessagetext.insert(tkinter.END,
                             "You win! Would you like to retry with the same board, use a new random board or return to the main menu?")

        # Commands for buttons in Warning Window:
        def retry():
            self.grab_release()
            self.destroy()

        def returntomenu():
            self.grab_release()
            self.master.destroy()
            self.master.master.deiconify()

        # Frame containing options for game won window
        gwbuttonsframe = Frame(self, bg=gwbg, padx=gwbpadx, pady=gwbpady)
        gwbuttonsframe.grid(row=2, column=0, sticky="EW")

        # Button allowing player to retry game with same board
        gwretrybutton = gamewontheme.themebutton(parent=gwbuttonsframe, t="Retry", c=retry)
        gwretrybutton.grid(row=0, column=0, pady=gwwpady, sticky="NS")

        # Button allowing player to return to main menu
        gwmainmenubutton = gamewontheme.themebutton(parent=gwbuttonsframe, t="Return to menu", c=returntomenu)
        gwmainmenubutton.grid(row=2, column=0, pady=gwwpady, sticky="NS")


class CopyRuleWindow(tkinter.Toplevel):
    def __init__(self, master):
        super().__init__(master)

        rows = 2 * self.master.newlightboarddata.num_rows - 1
        cols = 2 * self.master.newlightboarddata.num_cols - 1
        self.field = self.master.newlightboarddata.board_states.field
        self.lightboardtheme = self.master.lightboardtheme
        self.rulestates = Matrix.const(rows, cols, self.field, 0)

        # Config variables for readability
        crwbg = self.lightboardtheme.themebackgroundconfig.get("bg")
        crwbpadx = self.lightboardtheme.themebackgroundconfig.get("owpadx")
        crwbpady = self.lightboardtheme.themebackgroundconfig.get("pady")
        crwwpadx = self.lightboardtheme.themewidgetconfig.get("padx")
        crwwpady = self.lightboardtheme.themewidgetconfig.get("pady")

        # Frame containing all the lights
        crwlightsframe = Frame(self, bg=crwbg, padx=crwbpadx, pady=crwbpady)
        crwlightsframe.grid(row=1, column=0, sticky="EW")

        # Creating the buttons for the settings lights grid
        crwlightgrid = []  # 2D List containing all the buttons
        for r in range(rows):
            crwlightgridrow = []  # 1D list containing a row of buttons
            for c in range(cols):
                crwlightgridrow.append(self.lightboardtheme.themelightbutton(parent=crwlightsframe,
                                                                             bg=self.lightboardtheme.lightcolors[
                                                                                 self.rulestates.entries[r][c]]))
            crwlightgrid.append(crwlightgridrow)
        crwlightgrid[int((rows - 1) / 2)][int((cols - 1) / 2)].config(text="X")

        # Creating command for each button in settings lights grid
        def updatebuttonstate(r, c):
            def changerulestates():
                self.rulestates.entries[r][c] = self.field.add(self.rulestates.entries[r][c], 1)
                crwlightgrid[r][c].config(bg=self.lightboardtheme.lightcolors[self.rulestates.entries[r][c]])

            return changerulestates

        # Assigns command to each button and places each in the window
        for r in range(rows):
            for c in range(cols):
                crwlightgrid[r][c]["command"] = updatebuttonstate(r, c)
                crwlightgrid[r][c].grid(row=r, column=c)

        # Frame for settings menu:
        crwmenuframe = Frame(self, bg=crwbg, padx=crwbpadx, pady=crwbpady)
        crwmenuframe.grid(row=0, column=0, sticky="EW")

        # Creating command for closing with saving over old rule
        def saveandexit():
            self.master.newlightboarddata.board_rule = LightBoardAttributes.copyrule(self.rulestates)
            self.destroy()

        # Creating command for exiting without saving over old rule.
        def exitwithoutsaving():
            self.destroy()

        crwsaveandexitbutton = self.lightboardtheme.themebutton(parent=crwmenuframe,
                                                                t="Save and exit",
                                                                c=saveandexit)
        crwsaveandexitbutton.grid(row=0, column=0, padx=crwwpadx, pady=crwwpady)

        crwexitwithoutsavingbutton = self.lightboardtheme.themebutton(parent=crwmenuframe,
                                                                      t="Exit without saving",
                                                                      c=exitwithoutsaving)
        crwexitwithoutsavingbutton.grid(row=0, column=1, padx=crwwpadx, pady=crwwpady)


class IndividualRuleWindow(tkinter.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.lightboarddata = master.newlightboarddata.copylightboardattributes()
        self.lightboardtheme = master.lightboardtheme
        self.focusrow = 0  # row of element whose rule is being changed
        self.focuscolumn = 0  # column of element whose rule is being changed
        self.focusruleentry = None  # current entry of rule being changed
        self.changedstates = Matrix.const(self.lightboarddata.num_rows,
                                          self.lightboarddata.num_cols,
                                          self.lightboarddata.board_states.field, 0)

        # Config variables for readability
        irwbg = self.lightboardtheme.themebackgroundconfig.get("bg")
        irwbpadx = self.lightboardtheme.themebackgroundconfig.get("owpadx")
        irwbpady = self.lightboardtheme.themebackgroundconfig.get("pady")
        irwwpadx = self.lightboardtheme.themewidgetconfig.get("padx")
        irwwpady = self.lightboardtheme.themewidgetconfig.get("pady")

        self.config(bg=irwbg)
        # Frame for header of window
        irwheaderframe = Frame(self, bg=irwbg, bd=5, relief=SUNKEN)
        irwheaderframe.grid(row=0, column=0, padx=irwbpadx, pady=irwbpady, sticky="EW")

        # Label containing the header of the window
        irwheader = self.lightboardtheme.themelabel(parent=irwheaderframe,
                                                    t="Select a button whose rule you wish to change",
                                                    size="l")
        irwheader.config(bd=0, relief=FLAT, width=40)
        irwheader.grid(row=0, column=0)

        # Frame containing all the lights
        irwlightsframe = Frame(self, bg=irwbg, padx=irwbpadx, pady=irwbpady)
        irwlightsframe.grid(row=1, column=0, sticky="NS")

        # Creating the buttons for the settings lights grid
        irwlightgrid = []  # 2D List containing all the buttons
        for r in range(self.lightboarddata.num_rows):
            irwlightgrid.append([])  # 1D list containing a row of buttons
            for c in range(self.lightboarddata.num_cols):
                irwlightgrid[r].append(self.lightboardtheme.themelightbutton(parent=irwlightsframe,
                                                                             bg=self.lightboardtheme.themewidgetconfig.get(
                                                                                 "bg")))

        # Command to be given to each button when treated as an individual light
        def updatelightrulestate(r, c):
            def changelightrulestates():
                self.lightboarddata.board_rule[self.focusrow][self.focuscolumn].entries[r][c] \
                    = self.lightboarddata.board_states.field.add(
                    self.lightboarddata.board_rule[self.focusrow][self.focuscolumn].entries[r][c], 1)
                irwlightgrid[r][c].config(bg=self.lightboardtheme.lightcolors[
                    self.lightboarddata.board_rule[self.focusrow][self.focuscolumn].entries[r][c]])

            return changelightrulestates

        # Command to be given to each button when treated as a widget
        def updatelightwidgetstates(r, c):
            def changewidgetstates():
                self.focusrow = r
                self.focuscolumn = c
                for i in range(self.lightboarddata.num_rows):
                    for j in range(self.lightboarddata.num_cols):
                        irwlightgrid[i][j]["command"] = updatelightrulestate(i, j)
                        irwlightgrid[i][j].config(
                            bg=self.lightboardtheme.lightcolors[self.lightboarddata.board_rule[r][c].entries[i][j]],
                            text="")
                irwbackbutton.configure(state="active")

            return changewidgetstates

        # Assigning commands to each button
        for r in range(self.lightboarddata.num_rows):
            for c in range(self.lightboarddata.num_cols):
                irwlightgrid[r][c]["command"] = updatelightwidgetstates(r, c)
                irwlightgrid[r][c].grid(row=r, column=c, sticky="NEWS")

        # Frame containing the menu of the window
        irwmenuframe = Frame(self, bg=irwbg, padx=irwbpadx, pady=irwbpady)
        irwmenuframe.grid(row=2, column=0, sticky="NS")

        # Commands for button in above frame
        def goback():
            self.changedstates.entries[self.focusrow][self.focuscolumn] = self.lightboarddata.board_states.field.one()
            for r in range(self.lightboarddata.num_rows):
                for c in range(self.lightboarddata.num_cols):
                    irwlightgrid[r][c]["command"] = updatelightwidgetstates(r, c)
                    irwlightgrid[r][c].config(bg=self.lightboardtheme.themewidgetconfig.get("bg"))
                    if self.changedstates.entries[r][c] == self.lightboarddata.board_states.field.one():
                        irwlightgrid[r][c].config(text="X")
            irwbackbutton.configure(state="disabled")

        def saveandexit():
            self.master.newlightboarddata.board_rule = self.lightboarddata.board_rule
            self.destroy()

        def exitwithoutsaving():
            self.destroy()

        # Button allowing player to switch to a different light
        irwbackbutton = self.lightboardtheme.themebutton(parent=irwmenuframe,
                                                         t="Go back",
                                                         c=goback)
        irwbackbutton.config(state="disabled")
        irwbackbutton.grid(row=0, column=0, padx=irwwpadx, pady=irwwpady)
        # Button allowing player to save his rule and go back to the menu
        irwsaveandquit = self.lightboardtheme.themebutton(parent=irwmenuframe,
                                                          t="Save and exit",
                                                          c=saveandexit)
        irwsaveandquit.grid(row=0, column=1, padx=irwwpadx, pady=irwwpady)

        # Button allowing player to discard his rule and continue with the original rule
        irwexitwithoutsaving = self.lightboardtheme.themebutton(parent=irwmenuframe,
                                                                t="Exit without saving",
                                                                c=exitwithoutsaving)
        irwexitwithoutsaving.grid(row=0, column=2, padx=irwwpadx, pady=irwwpady)


class SetBoardWindow(tkinter.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.lightboarddata = self.master.newlightboarddata.copylightboardattributes()
        self.lightboardtheme = self.master.lightboardtheme

        # Config variables for readability
        sbwbg = self.lightboardtheme.themebackgroundconfig.get("bg")
        sbwbpadx = self.lightboardtheme.themebackgroundconfig.get("owpadx")
        sbwbpady = self.lightboardtheme.themebackgroundconfig.get("pady")
        sbwwpadx = self.lightboardtheme.themewidgetconfig.get("padx")
        sbwwpady = self.lightboardtheme.themewidgetconfig.get("pady")

        # Frame containing all the lights
        sbwlightsframe = Frame(self, bg=sbwbg, padx=sbwbpadx, pady=sbwbpady)
        sbwlightsframe.grid(row=0, column=0, sticky="EW")
        print(f"{self.lightboarddata.num_rows}, {self.lightboarddata.num_cols}")

        # Creating the buttons for the settings lights grid
        sbwlightgrid = []  # 2D List containing all the buttons
        for r in range(self.lightboarddata.num_rows):
            sbwlightgrid.append([])
            for c in range(self.lightboarddata.num_cols):
                sbwlightgrid[r].append(self.lightboardtheme.themelightbutton(parent=sbwlightsframe,
                                                                             bg=self.lightboardtheme.lightcolors[0]))

        # Creating command for each button in settings lights grid
        def updatebuttonstate(r, c):
            def changerulestates():
                self.lightboarddata.board_states.entries[r][c] = self.lightboarddata.board_states.field.add(
                    self.lightboarddata.board_states.entries[r][c], 1)
                sbwlightgrid[r][c].config(
                    bg=self.lightboardtheme.lightcolors[self.lightboarddata.board_states.entries[r][c]])

            return changerulestates

        # Assigns command to each button and places each in the window
        for r in range(self.lightboarddata.num_rows):
            for c in range(self.lightboarddata.num_cols):
                sbwlightgrid[r][c]["command"] = updatebuttonstate(r, c)
                sbwlightgrid[r][c].grid(row=r, column=c, sticky="EW")

        # Frame for settings menu:
        sbwmenuframe = Frame(self, bg=sbwbg, padx=sbwbpadx, pady=sbwbpady)
        sbwmenuframe.grid(row=1, column=0, sticky="EW")

        # Creating command for closing with saving over old rule
        def saveandexit():
            self.master.newlightboarddata.board_states = self.lightboarddata.board_states
            self.destroy()

        # Creating command for exiting without saving over old rule.
        def exitwithoutsaving():
            self.destroy()

        sbwsaveandexitbutton = self.lightboardtheme.themebutton(parent=sbwmenuframe,
                                                                t="Save and exit",
                                                                c=saveandexit)
        sbwsaveandexitbutton.grid(row=0, column=0, padx=sbwwpadx, pady=sbwwpady)

        sbwexitwithoutsavingbutton = self.lightboardtheme.themebutton(parent=sbwmenuframe,
                                                                      t="Exit without saving",
                                                                      c=exitwithoutsaving)
        sbwexitwithoutsavingbutton.grid(row=0, column=1, padx=sbwwpadx, pady=sbwwpady)