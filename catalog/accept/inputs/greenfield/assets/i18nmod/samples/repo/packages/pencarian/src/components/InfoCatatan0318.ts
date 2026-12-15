// pencarian/components/InfoCatatan0318.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoCatatan0318(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.cta'));
  lines.push(t('pencarian.empty.label'));
  lines.push("pakai t('pencarian.detail.caption') untuk teks");
  return lines;
}

