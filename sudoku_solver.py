import pygame
import random
import sys

sys.setrecursionlimit(2000)

pygame.font.init()

ANCHO = 540
ALTO_TABLERO = 540
ALTO_VENTANA = 650
PANTALLA = pygame.display.set_mode((ANCHO, ALTO_VENTANA))
pygame.display.set_caption("Sudoku Solver")

BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
AZUL = (0, 50, 150)   
VERDE = (0, 180, 0)     
ROJO = (220, 20, 60)    
GRIS = (220, 220, 220)  
ALERTA = (255, 0, 0)    

ESPACIO = ANCHO / 9
FUENTE = pygame.font.SysFont("consolas", 35, bold=True)
FUENTE_UI = pygame.font.SysFont("arial", 16)
FUENTE_ALERTA = pygame.font.SysFont("arial", 20, bold=True)

class SudokuEngine:
    def __init__(self):
        self.grid = [[0]*9 for _ in range(9)]
        self.grid_original = [[0]*9 for _ in range(9)]
        self.seleccion = None
        self.mensaje_error = ""
        self.generar_tablero(nivel="MEDIO")

    def es_valido(self, tablero, num, pos):
        """Valida si colocar 'num' en 'pos' es legal matemáticamente"""
        fila, col = pos
        # Fila
        if num in tablero[fila]: return False
        # Columna
        if num in [tablero[i][col] for i in range(9)]: return False
        # Caja 3x3
        box_x, box_y = col // 3, fila // 3
        for i in range(box_y*3, box_y*3 + 3):
            for j in range(box_x*3, box_x*3 + 3):
                if tablero[i][j] == num and (i, j) != pos:
                    return False
        return True

    def tablero_es_viable(self):
        """Verifica que el tablero inicial no tenga contradicciones obvias"""
        for i in range(9):
            for j in range(9):
                val = self.grid[i][j]
                if val != 0:
                    self.grid[i][j] = 0 # Lo sacamos temporalmente
                    if not self.es_valido(self.grid, val, (i,j)):
                        self.grid[i][j] = val # Restaurar
                        return False
                    self.grid[i][j] = val # Restaurar
        return True

    def resolver_logico(self, tablero):
        for i in range(9):
            for j in range(9):
                if tablero[i][j] == 0:
                    for num in range(1, 10):
                        if self.es_valido(tablero, num, (i, j)):
                            tablero[i][j] = num
                            if self.resolver_logico(tablero): return True
                            tablero[i][j] = 0
                    return False
        return True

    def generar_tablero(self, nivel="MEDIO"):
        self.mensaje_error = ""
        niveles = {'FACIL': 30, 'MEDIO': 45, 'DIFICIL': 58}
        huecos = niveles.get(nivel, 45)

        self.grid = [[0]*9 for _ in range(9)]
        
        for k in range(0, 9, 3):
            nums = list(range(1, 10))
            random.shuffle(nums)
            idx = 0
            for i in range(3):
                for j in range(3):
                    self.grid[k+i][k+j] = nums[idx]
                    idx += 1
        
        
        self.resolver_logico(self.grid)
        
        
        attempts = huecos
        while attempts > 0:
            row, col = random.randint(0,8), random.randint(0,8)
            if self.grid[row][col] != 0:
                self.grid[row][col] = 0
                attempts -= 1
        
        self.grid_original = [fila[:] for fila in self.grid]
        self.seleccion = None

    def modo_manual_limpiar(self):
        self.grid = [[0]*9 for _ in range(9)]
        self.grid_original = [[0]*9 for _ in range(9)]
        self.seleccion = None
        self.mensaje_error = ""

    def colocar_numero_manual(self, num):
        if self.seleccion:
            r, c = self.seleccion
            self.grid[r][c] = num
            self.grid_original[r][c] = num # Fijar como inicial
            self.mensaje_error = ""

# --- GUI ---

def dibujar_interfaz(motor, solucionando=False):
    PANTALLA.fill(BLANCO)
    
    # Selección
    if motor.seleccion and not solucionando:
        r, c = motor.seleccion
        pygame.draw.rect(PANTALLA, GRIS, (c*ESPACIO, r*ESPACIO, ESPACIO, ESPACIO))

    # Grid
    for i in range(10):
        grosor = 4 if i % 3 == 0 else 1
        pygame.draw.line(PANTALLA, NEGRO, (0, i*ESPACIO), (ANCHO, i*ESPACIO), grosor)
        pygame.draw.line(PANTALLA, NEGRO, (i*ESPACIO, 0), (i*ESPACIO, ALTO_TABLERO), grosor)

    # Números
    for i in range(9):
        for j in range(9):
            val = motor.grid[i][j]
            if val != 0:
                # Si es original azul, si es puesto por solver verde (temporalmente negro en GUI estática)
                color = AZUL if motor.grid_original[i][j] != 0 else NEGRO
                txt = FUENTE.render(str(val), 1, color)
                x = j * ESPACIO + (ESPACIO/2 - txt.get_width()/2)
                y = i * ESPACIO + (ESPACIO/2 - txt.get_height()/2)
                PANTALLA.blit(txt, (x, y))

    # UI Texto
    if not solucionando:
        txt_inst = FUENTE_UI.render("[A] Fácil  [B] Medio  [C] Difícil  |  [M] Manual", 1, NEGRO)
        txt_act = FUENTE_UI.render("[ESPACIO] Resolver   |   Click para editar", 1, AZUL)
        PANTALLA.blit(txt_inst, (10, ALTO_TABLERO + 15))
        PANTALLA.blit(txt_act, (10, ALTO_TABLERO + 45))
        
        if motor.mensaje_error:
            err = FUENTE_ALERTA.render(motor.mensaje_error, 1, ROJO)
            PANTALLA.blit(err, (300, ALTO_TABLERO + 45))

    pygame.display.update()

def visualizar_backtracking(motor):
    vacio = None
    for i in range(9):
        for j in range(9):
            if motor.grid[i][j] == 0:
                vacio = (i, j)
                break
        if vacio: break
    
    if not vacio: return True
    
    fila, col = vacio

    for num in range(1, 10):
        # Manejo de eventos CRÍTICO para evitar "No Responde"
        pygame.event.pump() 
        
        if motor.es_valido(motor.grid, num, (fila, col)):
            motor.grid[fila][col] = num
            
            # Dibujo optimizado (Partial Update)
            x, y = col * ESPACIO, fila * ESPACIO
            pygame.draw.rect(PANTALLA, BLANCO, (x, y, ESPACIO, ESPACIO))
            pygame.draw.rect(PANTALLA, VERDE, (x, y, ESPACIO, ESPACIO), 3)
            txt = FUENTE.render(str(num), 1, NEGRO)
            PANTALLA.blit(txt, (x+15, y+10))
            pygame.draw.rect(PANTALLA, NEGRO, (x, y, ESPACIO, ESPACIO), 1) # Restaurar linea fina
            pygame.display.update(pygame.Rect(x, y, ESPACIO, ESPACIO))

            if visualizar_backtracking(motor):
                return True

            # Backtrack
            motor.grid[fila][col] = 0
            pygame.draw.rect(PANTALLA, BLANCO, (x, y, ESPACIO, ESPACIO))
            pygame.draw.rect(PANTALLA, ROJO, (x, y, ESPACIO, ESPACIO), 3)
            pygame.display.update(pygame.Rect(x, y, ESPACIO, ESPACIO))

    return False

def main():
    motor = SudokuEngine()
    corriendo = True
    
    while corriendo:
        dibujar_interfaz(motor)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                corriendo = False
            
            # Mouse
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if pos[1] < ALTO_TABLERO:
                    c = int(pos[0] // ESPACIO)
                    r = int(pos[1] // ESPACIO)
                    motor.seleccion = (r, c)
            
            # Teclado
            if event.type == pygame.KEYDOWN:
                # --- NUEVOS CONTROLES ---
                if event.key == pygame.K_a: motor.generar_tablero("FACIL")
                if event.key == pygame.K_b: motor.generar_tablero("MEDIO")
                if event.key == pygame.K_c: motor.generar_tablero("DIFICIL")
                
                if event.key == pygame.K_m: motor.modo_manual_limpiar()
                
                if event.key == pygame.K_SPACE:
                    if motor.tablero_es_viable():
                        motor.seleccion = None
                        visualizar_backtracking(motor)
                    else:
                        motor.mensaje_error = "¡Tablero Inválido!"

                # Edición
                if motor.seleccion:
                    num = -1
                    if event.key == pygame.K_0 or event.key == pygame.K_BACKSPACE: num = 0
                    if event.key == pygame.K_1 or event.key == pygame.K_KP1: num = 1
                    if event.key == pygame.K_2 or event.key == pygame.K_KP2: num = 2
                    if event.key == pygame.K_3 or event.key == pygame.K_KP3: num = 3
                    if event.key == pygame.K_4 or event.key == pygame.K_KP4: num = 4
                    if event.key == pygame.K_5 or event.key == pygame.K_KP5: num = 5
                    if event.key == pygame.K_6 or event.key == pygame.K_KP6: num = 6
                    if event.key == pygame.K_7 or event.key == pygame.K_KP7: num = 7
                    if event.key == pygame.K_8 or event.key == pygame.K_KP8: num = 8
                    if event.key == pygame.K_9 or event.key == pygame.K_KP9: num = 9
                    
                    if num != -1:
                        motor.colocar_numero_manual(num)

    pygame.quit()

if __name__ == "__main__":
    main()