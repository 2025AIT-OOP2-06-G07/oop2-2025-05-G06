import os
import shutil
import markdown
import pdfkit
from abc import ABC, abstractmethod
from jinja2 import Template

class PDFExporterInterface(ABC):
    """PDF出力機能のインターフェース"""
    
    @abstractmethod
    def export(self, markdown_text: str, output_path: str) -> None:
        """
        Markdownテキストを受け取り、指定されたパスにPDFを出力する
        """
        pass

class PDFExporter(PDFExporterInterface):
    """Markdown -> HTML -> PDF 変換を行う具象クラス"""

    # デフォルトのCSSスタイル
    DEFAULT_CSS = """
    <style>
        body {
            font-family: "Yu Gothic", "Meiryo", "Noto Sans JP", sans-serif;
            font-size: 12pt;
            line-height: 1.6;
            color: #333;
            margin: 20px;
        }
        h1 {
            border-bottom: 2px solid #4169e1;
            padding-bottom: 5px;
            color: #000080;
        }
        h2 {
            border-left: 5px solid #4169e1;
            padding-left: 10px;
            background-color: #f0f8ff;
        }
        code {
            background-color: #f4f4f4;
            padding: 2px 5px;
            border-radius: 3px;
            font-family: Consolas, "Courier New", monospace;
        }
        pre {
            background-color: #f4f4f4;
            padding: 10px;
            border: 1px solid #ddd;
            overflow-x: auto;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin-bottom: 1rem;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #4169e1;
            color: white;
        }
    </style>
    """

    # HTMLテンプレート
    HTML_TEMPLATE = """
    <!DOCTYPE html>
    <html lang="ja">
    <head>
        <meta charset="UTF-8">
        <title>Report</title>
        {{ css }}
    </head>
    <body>
        {{ content }}
    </body>
    </html>
    """

    def __init__(self):
        self._check_wkhtmltopdf_installed()

    def _check_wkhtmltopdf_installed(self):
        """wkhtmltopdfがシステムにインストールされているか確認する"""
        if not shutil.which("wkhtmltopdf"):
            # Windowsなどでパスが通っていない場合、具体的なパス指定が必要になることがあります
            # 例: self.config = pdfkit.configuration(wkhtmltopdf='C:\\Program Files\\wkhtmltopdf\\bin\\wkhtmltopdf.exe')
            raise FileNotFoundError(
                "wkhtmltopdf が見つかりません。OSにインストールし、PATHを通してください。"
                "\nダウンロード: https://wkhtmltopdf.org/downloads.html"
            )
        self.config = None  # PATHが通っていればNoneでOK

    def export(self, markdown_text: str, output_path: str) -> None:
        """
        MarkdownをHTMLに変換し、その後PDFとして保存する
        
        Args:
            markdown_text (str): 変換元のMarkdownテキスト
            output_path (str): 出力先のファイルパス (.pdf)
        """
        try:
            # 1. Markdown -> HTML 変換
            # 'extra'拡張で表やコードブロックなどの記法に対応
            html_body = markdown.markdown(
                markdown_text, 
                extensions=['extra', 'tables', 'fenced_code', 'nl2br']
            )

            # 2. HTMLテンプレートへの埋め込み (Jinja2)
            template = Template(self.HTML_TEMPLATE)
            full_html = template.render(
                css=self.DEFAULT_CSS,
                content=html_body
            )

            # 3. HTML -> PDF 変換 (pdfkit)
            options = {
                'page-size': 'A4',
                'margin-top': '20mm',
                'margin-right': '20mm',
                'margin-bottom': '20mm',
                'margin-left': '20mm',
                'encoding': "UTF-8",
                'no-outline': None
            }

            print(f"Generating PDF to {output_path}...")
            pdfkit.from_string(
                full_html, 
                output_path, 
                options=options, 
                configuration=self.config
            )
            print("PDF generation successful.")

        except OSError as e:
            print(f"wkhtmltopdf Error: {e}")
            raise RuntimeError("PDF変換中にエラーが発生しました。wkhtmltopdfのインストールを確認してください。") from e
        except Exception as e:
            print(f"Unexpected Error: {e}")
            raise e

# テスト用コード
if __name__ == "__main__":
    sample_md = """