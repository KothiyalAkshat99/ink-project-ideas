// ulasan/pages/FormulirKesalahan0349.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKesalahan0349(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.dialog.note') untuk teks");
  lines.push(t('ulasan.list.title'));
  lines.push(t('ulasan.header.help'));
  return lines;
}

