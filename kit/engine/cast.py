"""Cast. villager() builds one character and returns its movable joints."""
import math
from toon import *

def villager():
    # character (faces -Y)
    root = pivot((0,0,0)); body = pivot((0,0,0.9), root); head = pivot((0,0,2.1), body)
    for x in (-.22, .22):
        cone((x,0,.12), (x,0,.6), .11, .12, skin, root)
        ball((x,-.08,.1), (.18,.26,.1), feet, root)
    cone((0,0,.45), (0,0,1.35), .62, .34, skirt, root)
    cone((0,0,1.28), (0,0,2.05), .40, .30, shirt, body)
    ball((0,0,2.02), (.31,.27,.13), shirt, body)
    cone((0,0,2.0), (0,0,2.3), .12, .12, skin, body, 0)

    HZ = 2.88
    ball((0,0,HZ), (.74,.66,.70), skin, head, .028)
    ball((0,.12,HZ+.14), (.79,.70,.68), hair, head)          # back hair
    ball((0,-.10,HZ+.50), (.62,.52,.28), hair, head, .018)   # fringe
    ball((.80,.10,HZ-.05), (.19,.19,.40), hair, head)        # side ponytail
    ball((.70,-.02,HZ+.27), (.10,.10,.10), red, head, .014)  # tie
    ball((-.73,0,HZ-.08), (.10,.08,.15), skin, head)

    eyes = []
    for x in (-.25, .25):
        e = pivot((x,-.62,HZ+.03), head); eyes.append(e)
        ball((x,-.615,HZ+.03), (.17,.07,.20), white, e, .016)
        ball((x,-.685,HZ+.02), (.075,.035,.095), dark, e, 0)
        ball((x-.025,-.718,HZ+.06), (.024,.012,.028), white, e, 0)
        stroke([(x-.13+.26*i/8, -.64-.01*math.sin(math.pi*i/8), HZ+.29+.05*math.sin(math.pi*i/8)) for i in range(9)], .022, dark, head)
    for x in (-.43, .43):
        ball((x,-.535,HZ-.21), (.11,.035,.065), blush, head, 0)

    def face_y(x, z):  # front surface of the head
        return -.66*math.sqrt(max(0, 1-(x/.74)**2-((z-HZ)/.70)**2))
    mouth = []
    for i in range(13):
        x = -.23+.46*i/12; z = HZ-.34+.13*(x/.23)**2
        mouth.append((x, face_y(x,z)-.022, z))
    stroke(mouth, .030, dark, head)
    for q in (mouth[0], mouth[-1]): ball(q, (.033,.033,.033), dark, head, 0)

    # left arm rests, right arm waves
    cone((-.34,0,1.92), (-.64,-.03,1.50), .13, .10, shirt, body)
    cone((-.63,-.03,1.52), (-.70,-.08,1.10), .085, .075, skin, body)
    ball((-.71,-.09,1.02), (.11,.10,.13), skin, body)
    shoulder = pivot((.34,0,1.92), body)
    cone((.34,0,1.92), (.82,-.08,1.86), .13, .10, shirt, shoulder)
    elbow = pivot((.82,-.08,1.86), shoulder)
    ball((.82,-.08,1.86), (.095,.095,.095), skin, elbow)
    cone((.82,-.08,1.86), (1.00,-.16,2.38), .085, .072, skin, elbow)
    ball((1.03,-.18,2.52), (.15,.09,.17), skin, elbow)
    for dx in (-.09,0,.09):
        cone((1.03+dx*.8,-.18,2.62), (1.03+dx*1.5,-.18,2.79), .040, .038, skin, elbow, .014)
        ball((1.03+dx*1.5,-.18,2.79), (.038,.038,.038), skin, elbow, .014)
    cone((.93,-.19,2.47), (.82,-.20,2.58), .045, .040, skin, elbow, .014)
    return dict(root=root, body=body, head=head, eyes=eyes, shoulder=shoulder, elbow=elbow)
