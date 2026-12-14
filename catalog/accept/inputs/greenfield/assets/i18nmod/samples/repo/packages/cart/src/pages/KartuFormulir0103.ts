// cart/pages/KartuFormulir0103.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuFormulir0103(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.label'));
  lines.push(t('cart.empty.cta'));
  lines.push(t('cart.dialog.title'));
  // TODO: t('cart.banner.action') belum ada terjemahan untuk mitra
  return lines;
}

