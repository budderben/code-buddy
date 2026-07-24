"""
AI Assistant Chat Window for code-Buddy.
Features streaming Ollama responses, sidebar conversation tree, search, model selection,
temperature slider, token counters, and markdown rendering.
"""
import uuid
import json
import markdown
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QTextBrowser, QTextEdit,
    QComboBox, QSlider, QSplitter, QFileDialog, QMessageBox, QFrame,
    QGraphicsDropShadowEffect
)
from PySide6.QtGui import QColor, QIcon, QFont
from PySide6.QtCore import Qt, QSize, Slot

from database.db_manager import DatabaseManager
from database.models import Conversation, Message
from ai.chat_engine.ollama_client import OllamaClient, OllamaWorkerThread
from ai.memory.semantic_memory import SemanticMemory
from gui.common import DARK_THEME_QSS

class ChatWindow(QMainWindow):
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.memory = SemanticMemory(db_manager)
        self.ollama = OllamaClient()
        self.worker_thread = None
        self.current_conversation_id = ""

        self.setWindowTitle("code-Buddy AI Assistant")
        self.resize(1050, 700)
        self.setStyleSheet(DARK_THEME_QSS)

        self._init_ui()
        self.refresh_conversations_list()
        self.load_models()

    def _init_ui(self):
        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        splitter = QSplitter(Qt.Horizontal, self)
        main_layout.addWidget(splitter)

        # --- Sidebar Panel ---
        sidebar = QFrame(self)
        sidebar.setObjectName("GlassPanel")
        sidebar.setMinimumWidth(260)
        sidebar.setMaximumWidth(320)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 12, 12, 12)
        sidebar_layout.setSpacing(10)

        from PySide6.QtWidgets import QStyle
        # Title / New Chat button
        new_chat_btn = QPushButton("New Conversation", sidebar)
        new_chat_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogNewFolder))
        new_chat_btn.setMinimumHeight(38)
        new_chat_btn.clicked.connect(self.start_new_conversation)
        sidebar_layout.addWidget(new_chat_btn)

        # Search Bar
        self.search_input = QLineEdit(sidebar)
        self.search_input.setPlaceholderText("Search chats...")
        self.search_input.textChanged.connect(self._filter_conversations)
        sidebar_layout.addWidget(self.search_input)

        # Conversations List
        self.conv_list = QListWidget(sidebar)
        self.conv_list.itemClicked.connect(self._on_conversation_selected)
        sidebar_layout.addWidget(self.conv_list)

        # Import / Export Actions
        io_layout = QHBoxLayout()
        export_btn = QPushButton("Export", sidebar)
        export_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        export_btn.clicked.connect(self.export_conversation)
        import_btn = QPushButton("Import", sidebar)
        import_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        import_btn.clicked.connect(self.import_conversation)
        io_layout.addWidget(export_btn)
        io_layout.addWidget(import_btn)
        sidebar_layout.addLayout(io_layout)

        splitter.addWidget(sidebar)

        # --- Chat Area ---
        chat_area = QFrame(self)
        chat_layout = QVBoxLayout(chat_area)
        chat_layout.setContentsMargins(16, 16, 16, 16)
        chat_layout.setSpacing(10)

        # Top Control Bar (Model, Temperature, Tokens)
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        model_label = QLabel("Model:", chat_area)
        top_bar.addWidget(model_label)
        self.model_combo = QComboBox(chat_area)
        self.model_combo.setMinimumWidth(160)
        top_bar.addWidget(self.model_combo)

        temp_label = QLabel("Temp:", chat_area)
        top_bar.addWidget(temp_label)
        self.temp_slider = QSlider(Qt.Horizontal, chat_area)
        self.temp_slider.setRange(0, 100)
        self.temp_slider.setValue(70)
        self.temp_slider.setFixedWidth(100)
        top_bar.addWidget(self.temp_slider)

        self.temp_val_label = QLabel("0.7", chat_area)
        self.temp_slider.valueChanged.connect(lambda v: self.temp_val_label.setText(f"{v/100:.1f}"))
        top_bar.addWidget(self.temp_val_label)

        top_bar.addStretch()

        self.token_label = QLabel("Tokens: 0", chat_area)
        self.token_label.setStyleSheet("color: #9CA3AF; font-size: 11px;")
        top_bar.addWidget(self.token_label)

        chat_layout.addLayout(top_bar)

        # Chat Text Viewer
        self.chat_display = QTextBrowser(chat_area)
        self.chat_display.setOpenExternalLinks(True)
        self.chat_display.setStyleSheet("""
            QTextBrowser {
                background-color: #181B28;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 10px;
                padding: 12px;
                font-size: 14px;
                line-height: 1.5;
            }
        """)
        chat_layout.addWidget(self.chat_display)

        # Prompt Input Panel
        input_panel = QHBoxLayout()
        input_panel.setSpacing(8)

        self.prompt_edit = QTextEdit(chat_area)
        self.prompt_edit.setPlaceholderText("Ask code-Buddy anything... (Ctrl+Enter to send)")
        self.prompt_edit.setMaximumHeight(80)
        input_panel.addWidget(self.prompt_edit)

        btn_vbox = QVBoxLayout()
        self.send_btn = QPushButton("Send", chat_area)
        self.send_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        self.send_btn.setMinimumHeight(40)
        self.send_btn.clicked.connect(self.send_message)
        btn_vbox.addWidget(self.send_btn)

        self.regen_btn = QPushButton("Regenerate", chat_area)
        self.regen_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        self.regen_btn.setToolTip("Regenerate last response")
        self.regen_btn.clicked.connect(self.regenerate_response)
        btn_vbox.addWidget(self.regen_btn)

        input_panel.addLayout(btn_vbox)
        chat_layout.addLayout(input_panel)

        splitter.addWidget(chat_area)
        splitter.setSizes([280, 770])

    def load_models(self):
        models = self.ollama.list_models()
        self.model_combo.clear()
        self.model_combo.addItems(models)

    def refresh_conversations_list(self):
        self.conv_list.clear()
        convs = self.db.get_conversations()
        for c in convs:
            item = QListWidgetItem(f"💬 {c.title}")
            item.setData(Qt.UserRole, c.id)
            self.conv_list.addItem(item)

        if not convs:
            self.start_new_conversation()

    def start_new_conversation(self):
        new_id = str(uuid.uuid4())
        conv = Conversation(id=new_id, title="New Conversation")
        self.db.create_conversation(conv)
        self.current_conversation_id = new_id
        self.refresh_conversations_list()
        self.chat_display.clear()
        self.append_system_message("Started a new conversation with code-Buddy.")

    def _on_conversation_selected(self, item: QListWidgetItem):
        conv_id = item.data(Qt.UserRole)
        self.current_conversation_id = conv_id
        self.load_messages_for_conversation(conv_id)

    def load_messages_for_conversation(self, conv_id: str):
        self.chat_display.clear()
        messages = self.db.get_messages(conv_id)
        for msg in messages:
            if msg.sender == "user":
                self.append_user_message(msg.content)
            elif msg.sender == "assistant":
                self.append_assistant_message(msg.content)

    def send_message(self):
        text = self.prompt_edit.toPlainText().strip()
        if not text:
            return

        if not self.current_conversation_id:
            self.start_new_conversation()

        # Update title if it's the first user message
        messages = self.db.get_messages(self.current_conversation_id)
        if not messages:
            title = text[:25] + ("..." if len(text) > 25 else "")
            with self.db._get_connection() as conn:
                conn.execute("UPDATE conversations SET title = ? WHERE id = ?", (title, self.current_conversation_id))
                conn.commit()
            self.refresh_conversations_list()

        # Add user message to DB & UI
        user_msg = Message(conversation_id=self.current_conversation_id, sender="user", content=text)
        self.db.add_message(user_msg)
        self.append_user_message(text)
        self.prompt_edit.clear()

        # Build context from memory
        memory_context = self.memory.build_context_prompt(text)
        system_prompt = "You are code-Buddy, a friendly, intelligent Linux AI assistant and productivity companion."
        if memory_context:
            system_prompt += "\n" + memory_context

        # Stream AI response
        history = []
        for m in self.db.get_messages(self.current_conversation_id):
            history.append({"role": m.sender, "content": m.content})

        model = self.model_combo.currentText() or "qwen2.5:latest"
        temp = self.temp_slider.value() / 100.0

        self.send_btn.setEnabled(False)
        self.append_assistant_placeholder()

        self.worker_thread = OllamaWorkerThread(
            base_url=self.ollama.base_url,
            model=model,
            messages=history,
            temperature=temp,
            system_prompt=system_prompt
        )
        self.worker_thread.chunk_received.connect(self._on_chunk_received)
        self.worker_thread.token_count_updated.connect(self._on_token_updated)
        self.worker_thread.finished_response.connect(self._on_finished_response)
        self.worker_thread.error_occurred.connect(self._on_error_occurred)
        self.worker_thread.start()

    def regenerate_response(self):
        messages = self.db.get_messages(self.current_conversation_id)
        if not messages:
            return
        if messages[-1].sender == "assistant":
            # Remove last assistant message
            with self.db._get_connection() as conn:
                conn.execute("DELETE FROM messages WHERE id = ?", (messages[-1].id,))
                conn.commit()
            self.load_messages_for_conversation(self.current_conversation_id)
        self.send_message()

    @Slot(str)
    def _on_chunk_received(self, chunk: str):
        # Update streaming HTML in chat display
        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.End)
        cursor.insertText(chunk)
        self.chat_display.ensureCursorVisible()

    @Slot(int)
    def _on_token_updated(self, tokens: int):
        self.token_label.setText(f"Tokens: {tokens}")

    @Slot(str, int)
    def _on_finished_response(self, full_text: str, tokens: int):
        self.send_btn.setEnabled(True)
        model = self.model_combo.currentText()
        assistant_msg = Message(
            conversation_id=self.current_conversation_id,
            sender="assistant",
            content=full_text,
            model=model,
            tokens=tokens
        )
        self.db.add_message(assistant_msg)
        self.load_messages_for_conversation(self.current_conversation_id)

    @Slot(str)
    def _on_error_occurred(self, err_msg: str):
        self.send_btn.setEnabled(True)
        self.append_system_message(f"⚠️ {err_msg}")

    def append_user_message(self, text: str):
        html = f"""
        <div style='margin-bottom: 12px; text-align: right;'>
            <span style='background-color: #7C3AED; color: #FFFFFF; padding: 8px 14px; border-radius: 12px; display: inline-block;'>
                {self._html_escape(text)}
            </span>
        </div>
        """
        self.chat_display.append(html)

    def append_assistant_message(self, text: str):
        rendered_md = markdown.markdown(text, extensions=['fenced_code', 'tables'])
        html = f"""
        <div style='margin-bottom: 14px;'>
            <div style='font-size: 11px; color: #9CA3AF; margin-bottom: 4px;'>🤖 code-Buddy</div>
            <div style='background-color: #232738; color: #F3F4F6; padding: 10px 14px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.08);'>
                {rendered_md}
            </div>
        </div>
        """
        self.chat_display.append(html)

    def append_assistant_placeholder(self):
        html = "<div style='font-size: 11px; color: #9CA3AF;'>🤖 code-Buddy thinking...</div>"
        self.chat_display.append(html)

    def append_system_message(self, text: str):
        html = f"<div style='margin-bottom: 10px; color: #9CA3AF; font-style: italic; font-size: 12px;'>ℹ️ {text}</div>"
        self.chat_display.append(html)

    def _html_escape(self, text: str) -> str:
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")

    def _filter_conversations(self, text: str):
        for i in range(self.conv_list.count()):
            item = self.conv_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())

    def export_conversation(self):
        if not self.current_conversation_id:
            return
        messages = self.db.get_messages(self.current_conversation_id)
        data = [{"sender": m.sender, "content": m.content, "timestamp": m.timestamp} for m in messages]
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Conversation", "chat_export.json", "JSON Files (*.json)")
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            QMessageBox.information(self, "Export Complete", f"Exported conversation to {file_path}")

    def import_conversation(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Import Conversation", "", "JSON Files (*.json)")
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.start_new_conversation()
                for item in data:
                    msg = Message(conversation_id=self.current_conversation_id, sender=item["sender"], content=item["content"])
                    self.db.add_message(msg)
                self.load_messages_for_conversation(self.current_conversation_id)
                QMessageBox.information(self, "Import Complete", "Conversation imported successfully!")
            except Exception as e:
                QMessageBox.warning(self, "Import Error", f"Failed to import: {str(e)}")
