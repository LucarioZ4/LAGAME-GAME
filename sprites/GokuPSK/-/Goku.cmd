;===============================================================================
;-------------------------------Commands----------------------------------------
;===============================================================================
[Remap]
x = x
y = y
z = z
a = a
b = b
c = c
s = s

[Command]
Name = "Super Jump"
Command = ~D,U
Time = 10

;-| Supers |-------------------------------------------------------

[Command]
Name = "ULTIMATE 1"
Command = ~D,D,x
Time = 30

[Command]
Name = "SUPER1"
Command = ~D,DF,F,a+b
Time = 30

;-| Specials |-------------------------------------------------------
[Command]
Name = "SPECIAL 1"
Command = ~D,DF,F,a
Time = 15

[Command]
Name = "SPECIAL 2"
Command = ~D,DB,B,a
Time = 15

[Command]
Name = "SPECIAL 3"
Command = ~D,DF,F,b
Time = 15

[Command]
Name = "SPECIAL 4"
Command = ~D,DB,B,b
Time = 15

[Command]
Name = "SPECIAL 5"
Command = ~D,DF,F,c
Time = 15

[Command]
Name = "SPECIAL 6"
Command = ~D,DB,B,c
Time = 15

[Command]
Name = "SPECIAL 7"
Command = ~D,D,b
Time = 15

[Command]
Name = "SPECIAL 8"
Command = ~D,DF,F,D,DF,F,b
Time = 50

[Command]
Name = "SPECIAL 9"
Command = ~D,DF,F,D,DF,F,c
Time = 50

[Command]
Name = "DownDownB"
Command = ~D,D,b
Time = 50

[Command]
Name = "DF"
Command = ~D,DF,F
Time = 15

[Defaults]

;-| Double Tap |-----------------------------------------------------------
[Command]
Name = "FF"     ;Required (do not remove)
Command = F, F
Time = 10

[Command]
Name = "BB"     ;Required (do not remove)
Command = B, B
Time = 10
;-| 2/3 Button Combination |-----------------------------------------------
[Command]
Name = "recovery" ;Required (do not remove)
Command = x+y
Time = 1

[Command]
Name = "recovery"
Command = y+z
Time = 1

[Command]
Name = "recovery"
Command = x+z
Time = 1

[Command]
Name = "recovery"
Command = a+b
Time = 1

[Command]
Name = "recovery"
Command = b+c
Time = 1

[Command]
Name = "recovery"
Command = a+c
Time = 1
;-| Dir + Button |---------------------------------------------------------
[Command]
Name = "back_x"
Command = /$B,x
Time = 1

[Command]
Name = "back_y"
Command = /$B,y
Time = 1

[Command]
Name = "back_z"
Command = /$B,z
Time = 1

[Command]
Name = "down_x"
Command = /$D,x
Time = 1

[Command]
Name = "down_y"
Command = /$D,y
Time = 1

[Command]
Name = "down_z"
Command = /$D,z
Time = 1

[Command]
Name = "fwd_x"
Command = /$F,x
Time = 1

[Command]
Name = "fwd_y"
Command = /$F,y
Time = 1

[Command]
Name = "fwd_z"
Command = /$F,z
Time = 1

[Command]
Name = "up_x"
Command = /$U,x
Time = 1

[Command]
Name = "up_y"
Command = /$U,y
Time = 1

[Command]
Name = "up_z"
Command = /$U,z
Time = 1

[Command]
Name = "back_a"
Command = /$B,a
Time = 1

[Command]
Name = "back_b"
Command = /$B,b
Time = 1

[Command]
Name = "back_c"
Command = /$B,c
Time = 1

[Command]
Name = "down_a"
Command = /$D,a
Time = 1

[Command]
Name = "down_b"
Command = /$D,b
Time = 1

[Command]
Name = "down_c"
Command = /$D,c
Time = 1

[Command]
Name = "fwd_a"
Command = /$F,a
Time = 1

[Command]
Name = "fwd_b"
Command = /$F,b
Time = 1

[Command]
Name = "fwd_c"
Command = /$F,c
Time = 1

[Command]
Name = "up_a"
Command = /$U,a
Time = 1

[Command]
Name = "up_b"
Command = /$U,b
Time = 1

[Command]
Name = "up_c"
Command = /$U,c
Time = 1
;-| Single Button |---------------------------------------------------------
[Command]
Name = "a"
Command = a
Time = 1

[Command]
Name = "b"
Command = b
Time = 1

[Command]
Name = "c"
Command = c
Time = 1

[Command]
Name = "x"
Command = x
Time = 1

[Command]
Name = "y"
Command = y
Time = 1

[Command]
Name = "z"
Command = z
Time = 1

[Command]
Name = "s"
Command = s
Time = 1
;-| Single Dir |------------------------------------------------------------
[Command]
Name = "fwd" ;Required (do not remove)
Command = $F
Time = 1

[Command]
Name = "downfwd"
Command = $DF
Time = 1

[Command]
Name = "down" ;Required (do not remove)
Command = $D
Time = 1

[Command]
Name = "downback"
Command = $DB
Time = 1

[Command]
Name = "back" ;Required (do not remove)
Command = $B
Time = 1

[Command]
Name = "upback"
Command = $UB
Time = 1

[Command]
Name = "up" ;Required (do not remove)
Command = $U
Time = 1

[Command]
Name = "upfwd"
Command = $UF
Time = 1
;-| Hold Button |--------------------------------------------------------------
[Command]
Name = "hold_x"
Command = /x
Time = 1

[Command]
Name = "hold_y"
Command = /y
Time = 1

[Command]
Name = "hold_z"
Command = /z
Time = 1

[Command]
Name = "hold_a"
Command = /a
Time = 1

[Command]
Name = "hold_b"
Command = /b
Time = 1

[Command]
Name = "hold_c"
Command = /c
Time = 1

[Command]
Name = "hold_s"
Command = /s
Time = 1
;-| Hold Dir |--------------------------------------------------------------
[Command]
Name = "holdfwd" ;Required (do not remove)
Command = /$F
Time = 1

[Command]
Name = "holddownfwd"
Command = /$DF
Time = 1

[Command]
Name = "holddown" ;Required (do not remove)
Command = /$D
Time = 1

[Command]
Name = "holddownback"
Command = /$DB
Time = 1

[Command]
Name = "holdback" ;Required (do not remove)
Command = /$B
Time = 1

[Command]
Name = "holdupback"
Command = /$UB
Time = 1

[Command]
Name = "holdup" ;Required (do not remove)
Command = /$U
Time = 1

[Command]
Name = "holdupfwd"
Command = /$UF
Time = 1

;===========================================================================
; Controls
[Statedef -1]
[State -1, String Reset]
type = ChangeState
triggerall = (var(54) = 0) && (power >= 1500) && (command = "z") && (statetype != A) && (stateno = [200,499]) && (!ailevel)
trigger1 = ctrl
trigger2 = numhelper(700) > 0
value = 515

[State -1, Guard Break]
type = ChangeState
triggerall = (numexplod(500520) = 0) && (command = "z") && (command = "holddown") && (statetype != A) && (!ailevel)
trigger1 = ctrl
value = 520

[State -1, Push Block (Stand)]
type = ChangeState
triggerall = (power >= 1000)
triggerall = (command = "a" && command = "b") || (command = "b" && command = "c") && (!ailevel)
trigger1 = stateno = [150,151]
value = 500130

[State -1, Push Block (Crouching)]
type = ChangeState
triggerall = (power >= 1000)
triggerall = (command = "a" && command = "b") || (command = "b" && command = "c") && (!ailevel)
trigger1 = stateno = [152,153]
value = 500131

[State -1, Push Block (Air)]
type = ChangeState
triggerall = (power >= 1000)
triggerall = (command = "a" && command = "b") || (command = "b" && command = "c") && (!ailevel)
trigger1 = stateno = 154
trigger2 = stateno = 155 && time <= 10
value = 500132

[State -1, Combo Breaker]
type = ChangeState
triggerall = (power >= 3000) && (stateno=[5000,5300]) && (enemynear,hitdefattr != SCA,HA,HT,HP,NT,ST) && (command = "a") && (command = "b") && (command = "c") && (roundstate = 2) && (!ailevel)
trigger1 = (movetype = H) 
value = 510
;===========================================================================
; Mode: Kaioken Power Down
[State 0, Mode: Kaioken Power Down]
Type = ChangeState
Trigger1 = Command = "holddown" && Command = "s" && StateType != A && !AILevel && Ctrl && Var(6)
Value = 1605
;===========================================================================
; Power Charge
[State 0, Power Charge]
Type = ChangeState
Triggerall = Power < PowerMax && (RoundState = 2) && (Alive) && (Ctrl) && (Pos y = 0)
Trigger1 = (Command = "s")
Value = 500
;===========================================================================
; Air Dash - Back
[State -1, Air BDash - Back]
Type = ChangeState
Triggerall = (stateType = A) && (stateno != 60) && (stateno != 65) && (stateno != 70) && (roundstate = 2)
Trigger1 = (Ctrl) && (Command = "BB")
Value = 66
;===========================================================================
; Air Dash - Fwd
[State -1, Air Dash - Fwd]
Type = ChangeState
Triggerall = (stateType = A) && (stateno != 60) && (stateno != 66)  && (stateno != 70) && (roundstate = 2)
Trigger1 = (Ctrl) && (Command = "FF")
Value = 65
;===========================================================================
; Run Fwd
[State -1, Run Fwd]
Type = ChangeState
Triggerall = (var(5) = 0) && (stateType != A) && (stateno != 60) && (stateno != 65) && (stateno != 66) && (stateno != 70) && (roundstate = 2)
Trigger1 = (Ctrl) && (Command = "FF")
Value = 60
;===========================================================================
; Backdash
[State -1, Back Dash]
Type = ChangeState
Triggerall = (var(5) = 0) && (stateType != A) && (stateno != 60) && (stateno != 65) && (stateno != 66)  && (stateno != 70) && (roundstate = 2)
Trigger1 = (Ctrl) && (Command = "BB")
Value = 70
;===========================================================================
; Super Jump
[State -1, Super Jump]
Type = ChangeState
Triggerall = Ctrl
Triggerall = RoundState = 2 && Alive
Triggerall = StateType != A || StateType = S || StateType = C
Triggerall = Pos Y >= 0
Trigger1 = AILevel = 0
Trigger1 = Command = "Super Jump"
Trigger2 = AILevel > 0
Trigger2 = Random < 500
Trigger2 = Enemy,Pos Y <= -100
Value = 80
;===========================================================================
; Air Special 1: Rush
[State -1, Air Special 1: Rush]
Type = ChangeState
Triggerall = (Power >= 500) && (Command = "SPECIAL 1") && (Cond(Stateno = 330 || Stateno = 240,StateType != A,StateType = A))
Trigger2 = NumHelper(700) && !AILevel
Trigger1 = Ctrl
Value = 1050
;===========================================================================
; Special 1: Rock Paper Scissors
[State -1, Special 1: Rock Paper Scissors]
Type = ChangeState
Triggerall = Stateno != 330 && Stateno != 240
Triggerall = (Power >= 500) && (Command = "SPECIAL 1") && (StateType != A)
Trigger2 = NumHelper(700) && !AILevel
Trigger1 = Ctrl
Value = 1000
;===========================================================================
; Special 2: Destructo Disk
[State -1, Special 2: Destructo Disk]
Type = ChangeState
;Triggerall = Stateno != 330 && Stateno != 240
Triggerall = (Power >= 500) && (Command = "SPECIAL 2") && !NumHelper(1100) ; && (StateType != A)
Trigger2 = NumHelper(700) && !AILevel
Trigger1 = Ctrl
Value = 1100
;===========================================================================
; Special 3: Ultimate Blow Strike
[State -1, Special 3: Ultimate Blow Strike]
Type = ChangeState
Triggerall = Stateno != 330 && Stateno != 240
Triggerall = (Power >= 1000) && (Command = "SPECIAL 3") && (StateType != A)
Trigger2 = NumHelper(700) && !AILevel
Trigger1 = Ctrl
Value = 1200
;===========================================================================
; Down B+C
[State -1, Down B+C]
Type = ChangeState
Value = 370
Triggerall = Power >= 250
Triggerall = (Command = "b") && (Command = "c") && (Command = "holddown")
Trigger1 = StateType != A
Trigger1 = Ctrl
;===========================================================================
; Special 4: Genkidama Shoot
;[State -1, Special 4: Genkidama Shoot] ; WIP
;Type = ChangeState
;Triggerall = Power >= 1000
;Triggerall = Fvar(6)
;Triggerall = (Command = "SPECIAL 4") && (StateType != A)
;Trigger1 = Ctrl
;Value = 1350
;===========================================================================
; Special 4: Genkidama Charge
;[State -1, Special 4: Genkidama Charge] ; WIP
;Type = ChangeState
;Triggerall = Fvar(6) < 3
;Triggerall = (Command = "DownDownB") && (StateType != A)
;Trigger1 = Ctrl
;Value = 1300
;===========================================================================
; Mode: Kaioken
[State 0, Mode: Kaioken]
Type = ChangeState
Trigger1 = Power >= 1000 && Command = "holddown" && Command = "hold_y" && StateType != A && !AILevel && Ctrl && !Var(6)
Value = 1600
;===========================================================================
; A+B - Air
[State -1, A+B - Air]
Type = ChangeState
Value = 345
Triggerall = Command = "a" && Command = "b"
Trigger1 = StateType = A
Triggerall = Power >= 250
Trigger1 = Ctrl
;===========================================================================
; A+B
[State -1, A+B]
Type = ChangeState
Value = 340
Triggerall = Command = "a" && Command = "b"
Trigger1 = StateType = S
Triggerall = Power >= 250
Trigger1 = Ctrl
;===========================================================================
; B+C
[State -1, B+C]
Type = ChangeState
Value = 350
Triggerall = Power >= 250
Triggerall = Command = "b" && Command = "c"
Trigger1 = StateType = S
Trigger1 = Ctrl
;===========================================================================
; Ki Blast: Down
;[State -1, Ki Blast: Down] ; WIP
;Type = ChangeState
;Value = 456
;Triggerall = Var(6)
;Triggerall = Power >= 250
;Triggerall = StateType = A
;Triggerall = Command = "x" && Command = "holddown"
;Trigger1 = Ctrl
;===========================================================================
; Ki Blast: Up
;[State -1, Ki Blast: Up] ; WIP
;Type = ChangeState
;Value = 455
;Triggerall = Var(6)
;Triggerall = Cond(Stateno = 50 || Stateno = 45,Time > 3,1)
;Triggerall = Power >= 250
;Triggerall = Command = "x" && Cond(Pos Y >= 0,Command = "holddown",Command = "holdup")
;Trigger1 = Ctrl
;===========================================================================
; Ki Blast
;[State -1, Ki Blast] ; WIP
;Type = ChangeState
;Value = 450
;Triggerall = Var(6)
;Triggerall = Power >= 250
;Triggerall = Command = "x" && Command != "holdup"
;Trigger1 = Ctrl
;===========================================================================
; Air Down A
[State -1, Air Down A]
Type = ChangeState
Value = 605
Triggerall = Command = "a" && Command = "holddown"
Trigger1 = StateType = A
Trigger1 = Ctrl
;===========================================================================
; Air Down B
[State -1, Air Down B]
Type = ChangeState
Value = 615
Triggerall = Command = "b" && Command = "holddown"
Trigger1 = StateType = A
Trigger1 = Cond(Stateno = 40 && Vel y >= const(velocity.jump.y),!Ctrl,Ctrl)
;===========================================================================
; Air Down C
[State -1, Air Down C]
Type = ChangeState
Value = 625
Triggerall = Command = "c" && Command = "holddown"
Trigger1 = StateType = A
Trigger1 = Ctrl
;===========================================================================
; Air A
[State -1, Air A]
Type = ChangeState
Value = 600
Triggerall = Command = "a"
Trigger1 = StateType = A
Trigger1 = Ctrl
;===========================================================================
; Air B
[State -1, Air B]
Type = ChangeState
Value = 610
Triggerall = Command = "b"
Trigger1 = StateType = A
Trigger1 = Ctrl
;===========================================================================
; Air C
[State -1, Air C]
Type = ChangeState
Value = 620
Triggerall = Command = "c"
Trigger1 = StateType = A
Trigger1 = Ctrl
;===========================================================================
; A
[State -1, A]
Type = ChangeState
Value = 200
Triggerall = Command = "a"
Trigger1 = StateType = S
Trigger1 = Ctrl
;===========================================================================
; Down A
[State -1, Down A]
Type = ChangeState
Value = 260
Triggerall = Command = "a" && Command = "holddown"
Trigger1 = StateType != A
Trigger1 = Ctrl
;===========================================================================
; Down B
[State -1, Down B]
Type = ChangeState
Value = 270
Triggerall = Command = "b" && Command = "holddown"
Trigger1 = StateType != A
Trigger1 = Ctrl
;===========================================================================
; Down C
[State -1, Down C]
Type = ChangeState
Value = 280
Triggerall = Command = "c" && Command = "holddown"
Trigger1 = StateType != A
Trigger1 = Ctrl
;===========================================================================
; B
[State -1, B]
Type = ChangeState
Value = 300
Triggerall = Command = "b"
Trigger1 = StateType = S
Trigger1 = Ctrl
;===========================================================================
; C
[State -1, C]
Type = ChangeState
Value = 400
Triggerall = Command = "c"
Trigger1 = StateType = S
Trigger1 = Ctrl
;===========================================================================
; Power Charge
[State -1, Power Charge]
Type = ChangeState
Triggerall = (power < 3000) && (Command = "s") && (Command != "holddown") && (stateType != A)
Trigger1 = Ctrl
Value = 500