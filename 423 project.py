from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time
import random


octa_vertices = (
    (1, 0, 0),    # 0: +X
    (-1, 0, 0),   # 1: -X
    (0, 1, 0),    # 2: +Y
    (0, -1, 0),   # 3: -Y
    (0, 0, 1),    # 4: +Z
    (0, 0, -1)    # 5: -Z
)


octa_faces = (
    (0, 2, 4),  # +X, +Y, +Z
    (0, 4, 3),  # +X, +Z, -Y
    (0, 3, 5),  # +X, -Y, -Z
    (0, 5, 2),  # +X, -Z, +Y

    (1, 4, 2),  # -X, +Z, +Y
    (1, 3, 4),  # -X, -Y, +Z
    (1, 5, 3),  # -X, -Z, -Y
    (1, 2, 5)   # -X, +Y, -Z
)

game_state = 0  
view_mode = 0 
guards_killed_count = 0
MAX_LIVES = 50
last_shot_time = 0 
ISLAND_RADIUS = 550
GEM_AGGRO_RADIUS = 200 
cheat_mode_active = False


p1_data = {'pos': [0, -700, 65], 'angle': 90.0, 'lives': 10, 'active': True}
p2_data = {'pos': [100, -700, 65], 'angle': 90.0, 'lives': 10, 'active': False}

player_bullets = []
guards_data = []
boss_bullets = []
boss_data = {'pos': [0, 250, 65], 'angle': 0, 'health': 100, 'active': False, 'last_shot_time': 0, 'move_direction': 1, 'movement_mode': 'orbit', 'last_mode_switch_time': 0}
rain_particles = [[random.uniform(-1000, 1000), random.uniform(-1000, 1000), random.uniform(200, 800)] for _ in range(100)]

for i in range(6):
    angle_rad = (2 * math.pi / 6) * i 
    gx = 450 * math.cos(angle_rad)
    gy = 450 * math.sin(angle_rad)
    guards_data.append({'pos': [gx, gy], 'bullets': [], 'alive': True, 'behavior': 'stationary', 'angle': angle_rad, 'mode': 'static'})

def reset_game():
    global game_state, view_mode, guards_killed_count, cheat_mode_active, last_shot_time
    global p1_data, p2_data, player_bullets, guards_data, boss_bullets, boss_data

    game_state = 0
    view_mode = 0
    guards_killed_count = 0
    cheat_mode_active = False
    last_shot_time = 0

    p1_data = {'pos': [0, -700, 65], 'angle': 90.0, 'lives': 50, 'active': True}
    p2_data = {'pos': [100, -700, 65], 'angle': 90.0, 'lives': 50, 'active': False}

    player_bullets.clear()
    guards_data.clear()
    boss_bullets.clear()

    boss_data = {'pos': [0, 250, 65], 'angle': 0, 'health': 100, 'active': False, 'last_shot_time': 0, 'move_direction': 1, 'movement_mode': 'orbit', 'last_mode_switch_time': 0}

    for i in range(6):
        angle_rad = (2 * math.pi / 6) * i
        gx = 450 * math.cos(angle_rad)
        gy = 450 * math.sin(angle_rad)
        guards_data.append({'pos': [gx, gy], 'bullets': [], 'alive': True, 'behavior': 'stationary', 'angle': angle_rad, 'mode': 'static'})
    
    generate_floating_tiles()


floating_tiles = []

def generate_floating_tiles(num_tiles=70):
    global floating_tiles
    floating_tiles.clear()
    tile_size = [80, 80, 30]
    for _ in range(num_tiles):
        angle = random.uniform(0, 2 * math.pi)
        radius = random.uniform(ISLAND_RADIUS + 100, ISLAND_RADIUS + 1200)
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        z = 50
        floating_tiles.append({'pos': [x, y, z], 'size': tile_size})

def draw_floating_tiles():
    glColor3f(1.0, 1.0, 0.0)
    for tile in floating_tiles:
        glPushMatrix()
        glTranslatef(tile['pos'][0], tile['pos'][1], tile['pos'][2])
        glScalef(tile['size'][0], tile['size'][1], tile['size'][2])
        glutSolidCube(1)
        glPopMatrix()

def is_colliding_with_tile(x, y):
    player_radius = 12
    for tile in floating_tiles:
        tx, ty, _ = tile['pos']
        sx, sy, _ = tile['size']
        if (tx - sx / 2 < x + player_radius and
            tx + sx / 2 > x - player_radius and
            ty - sy / 2 < y + player_radius and
            ty + sy / 2 > y - player_radius):
            return True
    return False


def draw_text(x, y, text, color=(1, 1, 1), font=GLUT_BITMAP_HELVETICA_18):
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity(); gluOrtho2D(0, 1200, 0, 800)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    glColor3f(*color); glRasterPos2f(x, y)
    for char in text: glutBitmapCharacter(font, ord(char))
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)

def draw_menu():
    glClearColor(0.05, 0.05, 0.1, 1.0); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glColor4f(0.1, 0.2, 0.3, 0.8)
    glBegin(GL_QUADS); glVertex2f(100, 100); glVertex2f(550, 100); glVertex2f(550, 700); glVertex2f(100, 700); glEnd()
    draw_text(150, 550, "[ START GAME ]", (0, 1, 0.8), GLUT_BITMAP_TIMES_ROMAN_24)
    draw_text(150, 450, "1 PLAYER MODE", (1, 1, 1), GLUT_BITMAP_HELVETICA_18)
    draw_text(150, 350, "2 PLAYER MODE", (1, 1, 1), GLUT_BITMAP_HELVETICA_18)
    glColor3f(1, 0, 0.3); glLineWidth(5); glBegin(GL_LINES); glVertex2f(600, 100); glVertex2f(600, 700); glEnd()
    draw_text(650, 450, "KILLZONE", (1, 0, 0), GLUT_BITMAP_TIMES_ROMAN_24)
    draw_text(650, 400, "V E C T O R", (1, 1, 1), GLUT_BITMAP_TIMES_ROMAN_24)
    glutSwapBuffers()

def mouseListener(button, state, x, y):
    global game_state, p2_data
    gl_y = 800 - y

    
    if game_state in [5, 6] and button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if 500 <= x <= 700 and 350 <= gl_y <= 400:
            reset_game()
            return

    if game_state == 0 and button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        gl_y = 800 - y
        if 150 <= x <= 450:
            if 530 <= gl_y <= 580 or 430 <= gl_y <= 480: 
                game_state = 1
                p2_data['active'] = False
            elif 330 <= gl_y <= 380: 
                game_state = 2
                p2_data['active'] = True

def draw_boss():
    if not boss_data['active']: return
    
    glPushMatrix()
    glTranslatef(boss_data['pos'][0], boss_data['pos'][1], boss_data['pos'][2])
    
    # Body
    glColor3f(0.2, 0.2, 0.2)
    glPushMatrix()
    glScalef(60, 60, 80)
    glutSolidCube(1)
    glPopMatrix()

    # Head
    glColor3f(0.4, 0.4, 0.4)
    glPushMatrix()
    glTranslatef(0, 0, 60)
    glutSolidSphere(30, 16, 16)
    glPopMatrix()

    # Guns
    gun_rotation_angle = time.time() * 20
    for i in range(7):
        angle = (2 * math.pi / 7) * i + math.radians(gun_rotation_angle)
        gx = 80 * math.cos(angle)
        gy = 80 * math.sin(angle)
        
        glPushMatrix()
        glTranslatef(gx, gy, 0)
        glRotatef(math.degrees(angle) + 90, 0, 0, 1)
        drawCylinder(5, 20, (1, 0, 0))
        glPopMatrix()
        
    glPopMatrix()

def handle_boss_logic():
    if not boss_data['active'] or boss_data['health'] <= 0 or cheat_mode_active: return

    current_time = time.time()

   
    if current_time - boss_data['last_mode_switch_time'] > 10:
        if boss_data['movement_mode'] == 'orbit':
            boss_data['movement_mode'] = 'right-left'
        else:
            boss_data['movement_mode'] = 'orbit'
        boss_data['last_mode_switch_time'] = current_time

   
    if boss_data['movement_mode'] == 'orbit':
        boss_data['angle'] += 0.005  # Adjust speed of orbit
        radius = ISLAND_RADIUS - 150
        boss_data['pos'][0] = radius * math.cos(boss_data['angle'])
        boss_data['pos'][1] = radius * math.sin(boss_data['angle'])
    else: 
        boss_data['pos'][0] += 2.0 * boss_data['move_direction']
        limit_x = math.sqrt(max(0, (ISLAND_RADIUS - 150)**2 - boss_data['pos'][1]**2))
        if boss_data['pos'][0] > limit_x: boss_data['move_direction'] = -1
        elif boss_data['pos'][0] < -limit_x: boss_data['move_direction'] = 1


   
    if (current_time - boss_data['last_shot_time']) > 4:
        targets = [p for p in [p1_data, p2_data] if p['active'] and p['lives'] > 0]
        if targets:
            for _ in range(3):
                target = random.choice(targets)
                bx, by, bz = boss_data['pos']
                dx, dy = target['pos'][0] - bx, target['pos'][1] - by
                dist = math.sqrt(dx**2 + dy**2)
                boss_bullets.append([bx, by, bz, (dx/dist)*15, (dy/dist)*15])
            boss_data['last_shot_time'] = current_time

def draw_guard_logic(guard):
    if not guard['alive']: return
    
    if cheat_mode_active:
        targets = []
    else:
        targets = [p for p in [p1_data, p2_data] if p['active'] and p['lives'] > 0]

    gx, gy = guard['pos']
    
    if not targets: 
        
        glPushMatrix(); glTranslatef(gx, gy, 0); draw_humanoid(False, 0); glPopMatrix()
        return
    
    nearest_player = min(targets, key=lambda p: math.sqrt((p['pos'][0]-gx)**2 + (p['pos'][1]-gy)**2))
    dx, dy = nearest_player['pos'][0] - gx, nearest_player['pos'][1] - gy
    target_angle = math.degrees(math.atan2(dy, dx)) - 90
    
    
    aggro_target = None
    for p in targets:
        if math.sqrt(p['pos'][0]**2 + p['pos'][1]**2) < GEM_AGGRO_RADIUS:
            aggro_target = p
            break

    if aggro_target:
        adx, ady = aggro_target['pos'][0] - gx, aggro_target['pos'][1] - gy
        adist = math.sqrt(adx**2 + ady**2)
        if adist > 15:
            guard['pos'][0] += (adx/adist) * 1.5
            guard['pos'][1] += (ady/adist) * 1.5
    else:
        
        speed = 0.0015
        if guard['behavior'] == 'mobile':
            if guard['mode'] == 'orbit':
                guard['angle'] += speed 
                guard['pos'][0] = (ISLAND_RADIUS - 50) * math.cos(guard['angle'])
                guard['pos'][1] = (ISLAND_RADIUS - 50) * math.sin(guard['angle'])
            elif guard['mode'] in ['L-R', 'R-L']:
                dir_mult = 1.0 if guard['mode'] == 'L-R' else -1.0
                guard['pos'][0] += 2.0 * dir_mult * speed * 100
                limit_x = math.sqrt(max(0, ISLAND_RADIUS**2 - guard['pos'][1]**2))
                if guard['pos'][0] > limit_x: guard['mode'] = 'R-L'
                elif guard['pos'][0] < -limit_x: guard['mode'] = 'L-R'

    glPushMatrix(); glTranslatef(gx, gy, 0); draw_humanoid(False, target_angle); glPopMatrix()

    
    for b in guard['bullets'][:]:
        b[0] += b[3]; b[1] += b[4]
        glColor3f(1.0, 0.1, 0.1); glPushMatrix(); glTranslatef(b[0], b[1], b[2]); glutSolidSphere(4, 8, 8); glPopMatrix()
        

        for p in [p1_data, p2_data]:
            if p['active'] and p['lives'] > 0 and math.sqrt((b[0]-p['pos'][0])**2 + (b[1]-p['pos'][1])**2) < 25:
                p['lives'] -= 1
                if b in guard['bullets']: guard['bullets'].remove(b)
        if abs(b[0]) > 2000 or abs(b[1]) > 2000: 
            if b in guard['bullets']: guard['bullets'].remove(b)

def handle_sentry_shooting():
    global last_shot_time
    if cheat_mode_active: return
    current_time = time.time()
    alive_targets = [p for p in [p1_data, p2_data] if p['active'] and p['lives'] > 0]
    if not alive_targets: return

    any_on_island = any(math.sqrt(p['pos'][0]**2 + p['pos'][1]**2) <= ISLAND_RADIUS for p in alive_targets)
    
    if any_on_island and (current_time - last_shot_time) > 4:
        alive_sentries = [g for g in guards_data if g['alive']]
        if alive_sentries:
            shooter = random.choice(alive_sentries)
            gx, gy = shooter['pos']
            
            if guards_killed_count >= 7:
                
                for i in range(8):
                    ang = math.radians(i * 45)
                    shooter['bullets'].append([gx, gy, 45, math.cos(ang)*10, math.sin(ang)*10])
            else:
                
                target = random.choice(alive_targets)
                dx, dy = target['pos'][0] - gx, target['pos'][1] - gy
                dist = math.sqrt(dx**2 + dy**2)
                shooter['bullets'].append([gx, gy, 45, (dx/dist)*12, (dy/dist)*12])
            
            last_shot_time = current_time

def spawn_mobile_enemy():
    angle = random.uniform(0, 2 * math.pi)
    gx = (ISLAND_RADIUS - 50) * math.cos(angle)
    gy = (ISLAND_RADIUS - 50) * math.sin(angle)
    mode = random.choice(['orbit', 'L-R', 'R-L'])
    guards_data.append({'pos': [gx, gy], 'bullets': [], 'alive': True, 'behavior': 'mobile', 'angle': angle, 'mode': mode})

def draw_rain():
    glColor3f(0.7, 0.7, 1.0); glBegin(GL_LINES)
    for p in rain_particles:
        glVertex3f(p[0], p[1], p[2]); glVertex3f(p[0], p[1], p[2] - 20)
        p[2] -= 15; 
        if p[2] < 0: p[2] = 800
    glEnd()

def drawCylinder(radius, height, color):
    glColor3f(*color); quad = gluNewQuadric(); gluCylinder(quad, radius, radius, height, 16, 1)

def draw_humanoid(is_player, angle):
    glPushMatrix()
    glRotatef(angle, 0, 0, 1)
    head_color, body_color, limb_color = ((1.0, 0.8, 0.6), (0.9, 0.1, 0.1), (0.1, 0.1, 0.4)) if is_player else ((0.4, 0.4, 0.4), (0.2, 0.2, 0.2), (0.1, 0.1, 0.1))
    glPushMatrix(); glTranslatef(0, 0, 35); glScalef(24, 16, 32); glutSolidCube(1); glPopMatrix()
    glPushMatrix(); glTranslatef(0, 0, 62); glColor3f(*head_color); glutSolidSphere(14, 16, 16); glPopMatrix()
    glPushMatrix(); glTranslatef(-8, 0, 0); drawCylinder(5, 22, limb_color); glPopMatrix()
    glPushMatrix(); glTranslatef(8, 0, 0); drawCylinder(5, 22, limb_color); glPopMatrix()
    glPushMatrix(); glTranslatef(-14, 0, 48); glRotatef(90, 1, 0, 0); drawCylinder(4, 25, limb_color); glPopMatrix()
    glPushMatrix(); glTranslatef(14, 0, 48); glRotatef(90, 1, 0, 0); drawCylinder(4, 25, limb_color); glPopMatrix()
    glPushMatrix(); glTranslatef(0, 20, 42); glRotatef(90, 1, 0, 0); drawCylinder(5, 30, (0.05, 0.05, 0.05)); glPopMatrix()
    glPopMatrix()

def draw_octahedron_custom(fill):
    
    if fill:
        glBegin(GL_TRIANGLES)
        for face in octa_faces:
            for vertex_idx in face:
                glVertex3fv(octa_vertices[vertex_idx])
        glEnd()
    else:
        glBegin(GL_LINES)
        for face in octa_faces:
           
            glVertex3fv(octa_vertices[face[0]])
            glVertex3fv(octa_vertices[face[1]])

            glVertex3fv(octa_vertices[face[1]])
            glVertex3fv(octa_vertices[face[2]])

            glVertex3fv(octa_vertices[face[2]])
            glVertex3fv(octa_vertices[face[0]])
        glEnd()

def draw_gem_and_table():
    glPushMatrix()
    glColor3f(0.3, 0.2, 0.1); drawCylinder(40, 45, (0.3, 0.2, 0.1))
    glTranslatef(0, 0, 45); quad = gluNewQuadric(); gluDisk(quad, 0, 55, 32, 1)
    glPushMatrix(); glTranslatef(0, 0, 50); 
    glRotatef(time.time() * 90, 0, 0, 1) # Z-axis rotation
    glRotatef(time.time() * 60, 0, 1, 0) # Y-axis rotation
    glRotatef(time.time() * 40, 1, 0, 0) # X-axis rotation
    glColor3f(0.0, 0.9, 1.0); glScalef(40, 40, 70); draw_octahedron_custom(True)     
    glColor3f(1.0, 1.0, 1.0); draw_octahedron_custom(False); glPopMatrix(); glPopMatrix()

def showScreen():
    global view_mode, guards_killed_count, game_state
    if game_state == 0: draw_menu(); return

    if game_state == 5:  
        glClearColor(0.05, 0.05, 0.1, 1.0); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        draw_text(520, 500, "YOU WIN!", (0, 1, 0.5), GLUT_BITMAP_TIMES_ROMAN_24)
        glColor3f(0.2, 0.2, 0.8); glBegin(GL_QUADS); glVertex2f(500, 350); glVertex2f(700, 350); glVertex2f(700, 400); glVertex2f(500, 400); glEnd()
        draw_text(560, 365, "RESTART", (1, 1, 1), GLUT_BITMAP_HELVETICA_18)
        glutSwapBuffers(); return

    if game_state == 6:  
        glClearColor(0.1, 0.05, 0.05, 1.0); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        draw_text(500, 500, "MISSION FAILED", (1, 0, 0), GLUT_BITMAP_TIMES_ROMAN_24)
        glColor3f(0.2, 0.2, 0.8); glBegin(GL_QUADS); glVertex2f(500, 350); glVertex2f(700, 350); glVertex2f(700, 400); glVertex2f(500, 400); glEnd()
        draw_text(560, 365, "RESTART", (1, 1, 1), GLUT_BITMAP_HELVETICA_18)
        glutSwapBuffers(); return

    sky_val = 0.05 if guards_killed_count >= 5 else 0.1
    glClearColor(sky_val, sky_val, sky_val + 0.1, 1.0); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); glEnable(GL_DEPTH_TEST)
    
    if p1_data['lives'] <= 0 and (not p2_data['active'] or p2_data['lives'] <= 0) and game_state not in [5, 6]:
        game_state = 6
        return
        
    if boss_data['active'] and boss_data['health'] <= 0 and game_state in [1, 2]:
        game_state = 3  

    if game_state == 4: 
        for p in [p1_data, p2_data]:
            if p['active'] and math.sqrt(p['pos'][0]**2 + p['pos'][1]**2) < 50:
                game_state = 5  
                return 

    if cheat_mode_active:
        draw_text(500, 700, "CHEAT MODE ON", (0,1,0))
        for p in [p1_data, p2_data]:
            if p['active'] and math.sqrt(p['pos'][0]**2 + p['pos'][1]**2) < 50:
                game_state = 5 
                return

    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    if view_mode == 0:
        gluPerspective(60, 1.5, 0.1, 6000); glMatrixMode(GL_MODELVIEW); glLoadIdentity()
        gluLookAt(0, -900, 1300, 0, 0, 0, 0, 0, 1)
    elif view_mode == 1:
        gluPerspective(55, 1.5, 0.1, 6000); glMatrixMode(GL_MODELVIEW); glLoadIdentity()
        
       
        gun_offset_x = math.cos(math.radians(p1_data['angle'])) * 30
        gun_offset_y = math.sin(math.radians(p1_data['angle'])) * 30
        
        eye_x = p1_data['pos'][0] + gun_offset_x
        eye_y = p1_data['pos'][1] + gun_offset_y
        eye_z = p1_data['pos'][2] + 10 
        
        center_x = p1_data['pos'][0] + math.cos(math.radians(p1_data['angle'])) * 100
        center_y = p1_data['pos'][1] + math.sin(math.radians(p1_data['angle'])) * 100
        center_z = p1_data['pos'][2] + 10
        
        gluLookAt(eye_x, eye_y, eye_z, center_x, center_y, center_z, 0, 0, 1)
    elif view_mode == 2:
        gluPerspective(55, 1.5, 0.1, 6000); glMatrixMode(GL_MODELVIEW); glLoadIdentity()
        
       
        gun_offset_x = math.cos(math.radians(p2_data['angle'])) * 30
        gun_offset_y = math.sin(math.radians(p2_data['angle'])) * 30
        
        eye_x = p2_data['pos'][0] + gun_offset_x
        eye_y = p2_data['pos'][1] + gun_offset_y
        eye_z = p2_data['pos'][2] + 10 
        
        center_x = p2_data['pos'][0] + math.cos(math.radians(p2_data['angle'])) * 100
        center_y = p2_data['pos'][1] + math.sin(math.radians(p2_data['angle'])) * 100
        center_z = p2_data['pos'][2] + 10
        
        gluLookAt(eye_x, eye_y, eye_z, center_x, center_y, center_z, 0, 0, 1)
        
    ocean_col = (0.05, 0.15, 0.25) if guards_killed_count >= 5 else (0.1, 0.3, 0.5)
    glColor3f(*ocean_col); glBegin(GL_QUADS); glVertex3f(-2500,-2500,-1); glVertex3f(2500,-2500,-1); glVertex3f(2500,2500,-1); glVertex3f(-2500,2500,-1); glEnd()
    glColor3f(0.2, 0.4, 0.2); glBegin(GL_POLYGON)
    for i in range(100): th = 2 * math.pi * i / 100; glVertex3f(ISLAND_RADIUS * math.cos(th), ISLAND_RADIUS * math.sin(th), 0.1)
    glEnd()
    
    draw_floating_tiles()
    draw_gem_and_table()
    if guards_killed_count >= 5: draw_rain()
    
    if not boss_data['active']:
        handle_sentry_shooting()
        for g in guards_data: draw_guard_logic(g)
    else:
        handle_boss_logic()
        draw_boss()

    if p1_data['lives'] > 0:
        glPushMatrix(); glTranslatef(p1_data['pos'][0], p1_data['pos'][1], 0); draw_humanoid(True, p1_data['angle'] - 90); glPopMatrix()
    if p2_data['active'] and p2_data['lives'] > 0:
        glPushMatrix(); glTranslatef(p2_data['pos'][0], p2_data['pos'][1], 0); draw_humanoid(True, p2_data['angle'] - 90); glPopMatrix()

    for pb in player_bullets[:]:
        pb[0]+=pb[3]; pb[1]+=pb[4]
        glPushMatrix(); glColor3f(1, 1, 0); glTranslatef(pb[0], pb[1], pb[2]); glutSolidSphere(5, 8, 8); glPopMatrix()
        
        hit_something = False
        if boss_data['active'] and boss_data['health'] > 0:
            if math.sqrt((pb[0]-boss_data['pos'][0])**2 + (pb[1]-boss_data['pos'][1])**2) < 60:
                boss_data['health'] -= 5
                player_bullets.remove(pb)
                hit_something = True

        if not hit_something:
            for g in guards_data:
                if g['alive'] and math.sqrt((pb[0]-g['pos'][0])**2 + (pb[1]-g['pos'][1])**2) < 40:
                    g['alive'] = False; guards_killed_count += 1
                    if guards_killed_count == 7: boss_data['active'] = True
                    player_bullets.remove(pb)
                    if guards_killed_count < 7 and guards_killed_count % 2 == 0: 
                        spawn_mobile_enemy(); spawn_mobile_enemy()
                    break
        if abs(pb[0]) > 2000 or abs(pb[1]) > 2000: 
            if pb in player_bullets: player_bullets.remove(pb)

    for bb in boss_bullets[:]:
        bb[0] += bb[3]; bb[1] += bb[4]
        glColor3f(1.0, 0.5, 0.0); glPushMatrix(); glTranslatef(bb[0], bb[1], bb[2]); glutSolidSphere(6, 8, 8); glPopMatrix()
        for p in [p1_data, p2_data]:
            if p['active'] and p['lives'] > 0 and math.sqrt((bb[0]-p['pos'][0])**2 + (bb[1]-p['pos'][1])**2) < 25:
                p['lives'] -= 1
                if bb in boss_bullets: boss_bullets.remove(bb)
        if abs(bb[0]) > 2000 or abs(bb[1]) > 2000:
            if bb in boss_bullets: boss_bullets.remove(bb)
            
    draw_text(20, 760, f"P1 LIVES: {p1_data['lives']}")
    if p2_data['active']: draw_text(20, 730, f"P2 LIVES: {p2_data['lives']}")
    draw_text(20, 700, f"KILLS: {guards_killed_count}")
    if boss_data['active']:
        draw_text(500, 750, f"BOSS HEALTH: {max(0, boss_data['health'])}", (1,0,0)) # Show 0 at minimum
    elif guards_killed_count >= 7: 
        draw_text(500, 750, "The BOSS has arrived!", (1,0,0))

    if game_state == 3:
        draw_text(420, 450, "you killed the enemy now collect your gem", (0, 1, 0.5), GLUT_BITMAP_HELVETICA_18)
        draw_text(470, 420, "press spacebar to continue", (1, 1, 1), GLUT_BITMAP_HELVETICA_18)

    glutSwapBuffers()

def keyboardListener(key, x, y):
    global view_mode, game_state, cheat_mode_active

    if key == b'c' or key == b'C':
        cheat_mode_active = not cheat_mode_active

    if game_state == 3 and key == b' ':
        game_state = 4  
        return
        
    if game_state in [0, 3, 5, 6]: return 

    
    if key == b's' or key == b'S':
        dist = math.sqrt(p1_data['pos'][0]**2 + p1_data['pos'][1]**2)
        if p1_data['lives'] > 0 and dist <= ISLAND_RADIUS:
            vx, vy = math.cos(math.radians(p1_data['angle']))*25, math.sin(math.radians(p1_data['angle']))*25
            player_bullets.append([p1_data['pos'][0], p1_data['pos'][1], 50, vx, vy])
    
    
    if p2_data['active'] and p2_data['lives'] > 0 and (key == b'k' or key == b'K'):
        dist = math.sqrt(p2_data['pos'][0]**2 + p2_data['pos'][1]**2)
        if dist <= ISLAND_RADIUS:
            vx, vy = math.cos(math.radians(p2_data['angle']))*25, math.sin(math.radians(p2_data['angle']))*25
            player_bullets.append([p2_data['pos'][0], p2_data['pos'][1], 50, vx, vy])

   
    if p2_data['active'] and p2_data['lives'] > 0:
        if key == b'w' or key == b'W':
            new_x = p2_data['pos'][0] + math.cos(math.radians(p2_data['angle'])) * 20
            new_y = p2_data['pos'][1] + math.sin(math.radians(p2_data['angle'])) * 20
            if not is_colliding_with_tile(new_x, new_y):
                p2_data['pos'][0] = new_x
                p2_data['pos'][1] = new_y
        if key == b'x' or key == b'X':
            new_x = p2_data['pos'][0] - math.cos(math.radians(p2_data['angle'])) * 20
            new_y = p2_data['pos'][1] - math.sin(math.radians(p2_data['angle'])) * 20
            if not is_colliding_with_tile(new_x, new_y):
                p2_data['pos'][0] = new_x
                p2_data['pos'][1] = new_y
        if key == b'a' or key == b'A': p2_data['angle'] += 6
        if key == b'd' or key == b'D': p2_data['angle'] -= 6

    if key == b'v' or key == b'V':
        if view_mode == 1:
            view_mode = 0
        else:
            view_mode = 1
    
    if key == b'y' or key == b'Y':
        if p2_data['active']:
            if view_mode == 2:
                view_mode = 0
            else:
                view_mode = 2

def specialKeyListener(key, x, y):
    global game_state
    if game_state in [0, 3, 5, 6]: return 

   
    if p1_data['lives'] > 0:
        if key == GLUT_KEY_UP:
            new_x = p1_data['pos'][0] + math.cos(math.radians(p1_data['angle'])) * 20
            new_y = p1_data['pos'][1] + math.sin(math.radians(p1_data['angle'])) * 20
            if not is_colliding_with_tile(new_x, new_y):
                p1_data['pos'][0] = new_x
                p1_data['pos'][1] = new_y
        if key == GLUT_KEY_DOWN:
            new_x = p1_data['pos'][0] - math.cos(math.radians(p1_data['angle'])) * 20
            new_y = p1_data['pos'][1] - math.sin(math.radians(p1_data['angle'])) * 20
            if not is_colliding_with_tile(new_x, new_y):
                p1_data['pos'][0] = new_x
                p1_data['pos'][1] = new_y
        if key == GLUT_KEY_LEFT: p1_data['angle'] += 6
        if key == GLUT_KEY_RIGHT: p1_data['angle'] -= 6

def main():
    glutInit(); glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH); glutInitWindowSize(1200, 800)
    glutCreateWindow(b"KILLZONE VECTOR - HARDCORE")
    generate_floating_tiles()
    glEnable(GL_DEPTH_TEST); glEnable(GL_BLEND)
    glutDisplayFunc(showScreen); glutIdleFunc(showScreen)
    glutMouseFunc(mouseListener); glutSpecialFunc(specialKeyListener); glutKeyboardFunc(keyboardListener); glutMainLoop()

if __name__ == "__main__": main()