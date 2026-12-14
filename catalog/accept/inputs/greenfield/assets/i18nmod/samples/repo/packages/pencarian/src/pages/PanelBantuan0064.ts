// pencarian/pages/PanelBantuan0064.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0064(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.note'));
  lines.push(t('pencarian.form.help'));
  lines.push(t ('pencarian.summary.subtitle'));
  lines.push("pakai t('pencarian.header.caption') untuk teks");
  lines.push(t('pencarian.error.note'));
  return lines;
}

