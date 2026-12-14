// promo/utils/KesalahanPilihan0440.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPilihan0440(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.title'));
  lines.push(t('promo.empty.label'));
  lines.push(t('promo.empty.action'));
  lines.push(t ("promo.error.help"));
  lines.push("pakai t('promo.dialog.note') untuk teks");
  return lines;
}

