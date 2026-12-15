// ulasan/components/CatatanFilter0171.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFilter0171(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.label'));
  lines.push(t('ulasan.dialog.action'));
  lines.push(t('ulasan.banner.label'));
  lines.push(t('ulasan.summary.title'));
  lines.push("pakai t('ulasan.empty.title') untuk teks");
  lines.push(t('ulasan.empty.title'));
  return lines;
}

