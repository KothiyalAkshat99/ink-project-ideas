// toko/pages/RiwayatBantuan0253.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBantuan0253(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.subtitle'));
  // TODO: t('toko.footer.title') belum ada terjemahan untuk mitra
  lines.push(t('toko.footer.cta'));
  lines.push(tp('toko.count.items', items.length));
  lines.push(t("toko.form.cta", { amount: fmtRp(total) }));
  lines.push(t('toko.list.action'));
  return lines;
}

