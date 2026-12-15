// cart/pages/BannerStatus0262.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerStatus0262(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('cart.dialog.subtitle'));
  // TODO: t('cart.form.action') belum ada terjemahan untuk mitra
  return lines;
}

