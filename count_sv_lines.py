#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from pathlib import Path
from typing import Dict, Tuple

class SVLineCounter:
    def __init__(self, extensions=None):
        """
        初始化代码行计数器
        :param extensions: 要统计的文件扩展名列表，默认为 ['.sv']
        """
        self.extensions = extensions or ['.sv']
        self.stats = {
            'total_files': 0,
            'total_lines': 0,
            'code_lines': 0,
            'empty_lines': 0,
            'comment_lines': 0
        }
        self.file_stats = []

    def is_target_file(self, filepath: Path) -> bool:
        return filepath.suffix.lower() in self.extensions

    def count_lines(self, filepath: Path) -> Dict[str, int]:
        """
        统计单个文件的行数（总行、代码行、空行、注释行）
        """
        result = {
            'total': 0,
            'code': 0,
            'empty': 0,
            'comment': 0
        }

        in_block_comment = False

        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    result['total'] += 1
                    stripped = line.strip()

                    if not stripped:
                        result['empty'] += 1
                        continue

                    # 处理块注释
                    if in_block_comment:
                        result['comment'] += 1
                        if '*/' in stripped:
                            in_block_comment = False
                        continue

                    if '/*' in stripped:
                        result['comment'] += 1
                        if '*/' not in stripped:
                            in_block_comment = True
                        continue

                    if stripped.startswith('//'):
                        result['comment'] += 1
                        continue

                    result['code'] += 1
        except Exception as e:
            print(f"⚠️ 读取文件失败 {filepath}: {e}")

        return result

    def scan_directory(self, root_dir: str):
        root_path = Path(root_dir).resolve()
        if not root_path.exists():
            print(f"❌ 目录不存在: {root_dir}")
            return

        print(f"🔍 开始扫描目录: {root_path}\n")

        for filepath in root_path.rglob('*'):
            if filepath.is_file() and self.is_target_file(filepath):
                self.stats['total_files'] += 1
                file_stat = self.count_lines(filepath)

                self.stats['total_lines'] += file_stat['total']
                self.stats['code_lines'] += file_stat['code']
                self.stats['empty_lines'] += file_stat['empty']
                self.stats['comment_lines'] += file_stat['comment']

                self.file_stats.append({
                    'path': str(filepath.relative_to(root_path)),
                    **file_stat
                })

    def print_report(self, show_details: bool = True):
        print("\n" + "=" * 60)
        print("📊 代码行数统计报告")
        print("=" * 60)
        print(f"📁 文件总数:      {self.stats['total_files']}")
        print(f"📏 总行数:        {self.stats['total_lines']}")
        print(f"💻 代码行:        {self.stats['code_lines']}")
        print(f"📭 空行:          {self.stats['empty_lines']}")
        print(f"💬 注释行:        {self.stats['comment_lines']}")

        if self.stats['total_lines'] > 0:
            code_ratio = self.stats['code_lines'] / self.stats['total_lines'] * 100
            print(f"📈 代码占比:      {code_ratio:.2f}%")

        print("=" * 60)

        if show_details and self.file_stats:
            print("\n📄 文件详情:")
            print(f"{'文件路径':<50} {'总行':>6} {'代码':>6} {'空行':>6} {'注释':>6}")
            print("-" * 80)
            for f in sorted(self.file_stats, key=lambda x: x['total'], reverse=True):
                print(f"{f['path']:<50} {f['total']:>6} {f['code']:>6} {f['empty']:>6} {f['comment']:>6}")
            print("-" * 80)

    def export_csv(self, output_file: str = "line_count_report.csv"):
        import csv
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['文件路径', '总行数', '代码行', '空行', '注释行'])
            for stat in self.file_stats:
                writer.writerow([
                    stat['path'],
                    stat['total'],
                    stat['code'],
                    stat['empty'],
                    stat['comment']
                ])
        print(f"\n✅ 报告已导出至: {output_file}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="统计 SystemVerilog 文件代码行数")
    parser.add_argument("directory", nargs="?", default=".", help="要扫描的目录路径（默认为当前目录）")
    parser.add_argument("-e", "--extensions", nargs="+", default=[".sv"], help="要统计的文件扩展名（默认: .sv）")
    parser.add_argument("-nd", "--no-details", action="store_true", help="不显示每个文件的详细信息")
    parser.add_argument("-o", "--output", type=str, help="导出统计结果为 CSV 文件")
    parser.add_argument("-v", "--verbose", action="store_true", help="显示详细处理信息")

    args = parser.parse_args()

    counter = SVLineCounter(extensions=args.extensions)
    counter.scan_directory(args.directory)
    counter.print_report(show_details=not args.no_details)

    if args.output:
        counter.export_csv(args.output)

    if counter.stats['total_files'] == 0:
        print(f"\n⚠️ 未找到任何 {' '.join(args.extensions)} 文件")
        sys.exit(1)


if __name__ == "__main__":
    main()