import sys
import os
from PyQt5.QtWidgets import (
	QApplication, QMainWindow, QWidget, QLabel, QPushButton, QFileDialog,
	QVBoxLayout, QHBoxLayout, QLineEdit, QProgressBar, QTextEdit
)
from PyQt5.QtCore import Qt, QObject, QThread, pyqtSignal

from pdf_image_extractor import extract_images


class ExtractWorker(QObject):
	progress = pyqtSignal(int, int, int)  # current_page, total_pages, total_images
	finished = pyqtSignal(int)
	error = pyqtSignal(str)

	def __init__(self, pdf_path: str, output_dir: str):
		super().__init__()
		self.pdf_path = pdf_path
		self.output_dir = output_dir

	def run(self):
		try:
			total = extract_images(self.pdf_path, self.output_dir, self._progress_bridge)
			self.finished.emit(total)
		except Exception as e:
			self.error.emit(str(e))

	def _progress_bridge(self, current_page: int, total_pages: int, total_images: int):
		self.progress.emit(current_page, total_pages, total_images)


class MainWindow(QMainWindow):
	def __init__(self):
		super().__init__()
		self.setWindowTitle("PDF 이미지 추출기 (PyMuPDF + PyQt5)")
		self.resize(600, 400)
		self._worker_thread = None
		self._worker = None
		self._build_ui()

	def _build_ui(self):
		central = QWidget()
		layout = QVBoxLayout()

		# PDF 선택
		pdf_row = QHBoxLayout()
		self.pdf_path_edit = QLineEdit()
		self.pdf_path_edit.setPlaceholderText("PDF 파일 경로...")
		btn_pdf = QPushButton("PDF 선택")
		btn_pdf.clicked.connect(self.select_pdf)
		pdf_row.addWidget(QLabel("PDF 파일:"))
		pdf_row.addWidget(self.pdf_path_edit)
		pdf_row.addWidget(btn_pdf)

		# 출력 디렉터리 선택
		out_row = QHBoxLayout()
		self.output_dir_edit = QLineEdit()
		self.output_dir_edit.setPlaceholderText("이미지 저장할 폴더 경로...")
		btn_out = QPushButton("폴더 선택")
		btn_out.clicked.connect(self.select_output_dir)
		out_row.addWidget(QLabel("출력 폴더:"))
		out_row.addWidget(self.output_dir_edit)
		out_row.addWidget(btn_out)

		# 진행 상황
		self.progress_bar = QProgressBar()
		self.progress_bar.setRange(0, 100)
		self.status_label = QLabel("대기 중")

		# 로그 창
		self.log_view = QTextEdit()
		self.log_view.setReadOnly(True)

		# 추출 버튼
		self.extract_btn = QPushButton("이미지 추출 시작")
		self.extract_btn.clicked.connect(self.start_extraction)

		layout.addLayout(pdf_row)
		layout.addLayout(out_row)
		layout.addWidget(self.extract_btn)
		layout.addWidget(self.progress_bar)
		layout.addWidget(self.status_label)
		layout.addWidget(QLabel("로그:"))
		layout.addWidget(self.log_view, 1)

		central.setLayout(layout)
		self.setCentralWidget(central)

	def log(self, message: str):
		self.log_view.append(message)

	def select_pdf(self):
		file_path, _ = QFileDialog.getOpenFileName(self, "PDF 파일 선택", "", "PDF Files (*.pdf)")
		if file_path:
			self.pdf_path_edit.setText(file_path)
			self.log(f"PDF 선택: {file_path}")

	def select_output_dir(self):
		dir_path = QFileDialog.getExistingDirectory(self, "출력 폴더 선택", "")
		if dir_path:
			self.output_dir_edit.setText(dir_path)
			self.log(f"출력 폴더 설정: {dir_path}")

	def start_extraction(self):
		pdf_path = self.pdf_path_edit.text().strip()
		output_dir = self.output_dir_edit.text().strip()
		if not pdf_path:
			self.log("[오류] PDF 파일을 선택하세요.")
			return
		if not os.path.isfile(pdf_path):
			self.log("[오류] 존재하지 않는 PDF 경로입니다.")
			return
		if not output_dir:
			self.log("[오류] 출력 폴더를 선택하세요.")
			return
		if not os.path.isdir(output_dir):
			try:
				os.makedirs(output_dir, exist_ok=True)
			except Exception as e:
				self.log(f"[오류] 출력 폴더 생성 실패: {e}")
				return

		self.extract_btn.setEnabled(False)
		self.status_label.setText("추출 중...")
		self.progress_bar.setValue(0)
		self.log("이미지 추출을 시작합니다...")

		self._worker_thread = QThread()
		self._worker = ExtractWorker(pdf_path, output_dir)
		self._worker.moveToThread(self._worker_thread)

		self._worker_thread.started.connect(self._worker.run)
		self._worker.progress.connect(self.on_progress)
		self._worker.finished.connect(self.on_finished)
		self._worker.error.connect(self.on_error)
		self._worker.finished.connect(self._worker_thread.quit)
		self._worker.error.connect(self._worker_thread.quit)
		self._worker_thread.finished.connect(self._cleanup_thread)

		self._worker_thread.start()

	def on_progress(self, current_page: int, total_pages: int, total_images: int):
		percent = int((current_page / total_pages) * 100)
		self.progress_bar.setValue(percent)
		self.status_label.setText(f"페이지 {current_page}/{total_pages} 처리 중 (누적 이미지 {total_images})")

	def on_finished(self, total_images: int):
		self.log(f"완료: 총 {total_images}개의 이미지를 추출했습니다.")
		self.status_label.setText("완료")
		self.extract_btn.setEnabled(True)
		self.progress_bar.setValue(100)

	def on_error(self, message: str):
		self.log(f"[에러] {message}")
		self.status_label.setText("에러 발생")
		self.extract_btn.setEnabled(True)

	def _cleanup_thread(self):
		self._worker_thread = None
		self._worker = None


def main():
	app = QApplication(sys.argv)
	win = MainWindow()
	win.show()
	sys.exit(app.exec_())


if __name__ == "__main__":
	main()

