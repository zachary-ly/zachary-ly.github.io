import pygame

WINDOW_SIZE = (1280, 720)
LOGICAL_SIZE = (640, 360)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Neon Duo | 00")
    canvas = pygame.Surface(LOGICAL_SIZE)
    clock = pygame.time.Clock()
    running = True

    while running:
        clock.tick(60)

        # 输入：接收关闭窗口的请求
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # 更新：本关让小球停在画布中心
        center = canvas.get_rect().center

        # 绘制：先画背景，再画小球，最后放大显示
        canvas.fill("#071426")
        pygame.draw.circle(canvas, "#22D3E6", center, 20)
        pygame.transform.scale(canvas, WINDOW_SIZE, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
