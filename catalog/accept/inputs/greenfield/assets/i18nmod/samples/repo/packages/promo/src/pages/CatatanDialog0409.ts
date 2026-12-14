// promo/pages/CatatanDialog0409.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDialog0409(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.detail.label'));
  lines.push("pakai t('promo.empty.title') untuk teks");
  lines.push("pakai t('promo.dialog.note') untuk teks");
  return lines;
}

