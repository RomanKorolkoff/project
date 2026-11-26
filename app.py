# src/app.py
import flet as ft

# --- Domain / Application: карты ---
from application.use_cases.create_card import CreateCardUseCase
from application.use_cases.list_cards import ListCardsUseCase

# --- Domain / Application: mindmap ---
from application.use_cases.mindmap_use_cases import (
    AddNodeUseCase, AddEdgeUseCase, RenameNodeUseCase, RenameEdgeUseCase,
)

# --- Infrastructure ---
from infrastructure.repositories.in_memory_card_repository import InMemoryCardRepository
from infrastructure.repositories.in_memory_mindmap_repository import InMemoryMindmapRepository

# --- Presentation ---
from presentation.components.lotus_navigation_bar import LotusNavigationBar
from presentation.pages.home_view import HomeView
from presentation.pages.main_page import MainPage
from presentation.pages.mindmap_view import MindmapView
from presentation.themes.colors import LOTUS_PURPLE, LOTUS_BG


def create_app(page: ft.Page):
    page.title = "Метод Лотоса"
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(color_scheme_seed=LOTUS_PURPLE)
    page.bgcolor = LOTUS_BG
    page.padding = 0
    page.spacing = 0

    # ================= Composition Root =================

    # --- Card dependencies ---
    card_repo = InMemoryCardRepository()
    list_cards_uc = ListCardsUseCase(card_repo)
    create_card_uc = CreateCardUseCase(card_repo)

    # --- Mindmap dependencies ---
    mindmap_repo = InMemoryMindmapRepository()
    add_node_uc = AddNodeUseCase(mindmap_repo)
    add_edge_uc = AddEdgeUseCase(mindmap_repo)
    rename_node_uc = RenameNodeUseCase(mindmap_repo)
    rename_edge_uc = RenameEdgeUseCase(mindmap_repo)

    # --- Сборка UI ---

    # forward-declare, чтобы HomeView мог ссылаться на open_mindmap,
    # а open_mindmap — на main_page
    main_page: MainPage | None = None

    def open_mindmap(card):
        mm_view = MindmapView(
            card=card,
            repo=mindmap_repo,
            add_node_uc=add_node_uc,
            add_edge_uc=add_edge_uc,
            rename_node_uc=rename_node_uc,
            rename_edge_uc=rename_edge_uc,
            on_back=lambda: main_page.show_home(),
        )
        main_page.show_mindmap(mm_view)

    home_view = HomeView(
        list_uc=list_cards_uc,
        create_uc=create_card_uc,
        on_card_click=open_mindmap,
    )

    main_page = MainPage(home_view=home_view)

    page.add(main_page)
    page.navigation_bar = LotusNavigationBar(
        on_change=main_page.handle_nav_change,
        selected_index=main_page.selected_index,
    )
    page.update()