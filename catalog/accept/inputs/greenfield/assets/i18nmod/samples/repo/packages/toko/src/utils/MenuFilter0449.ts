// toko/utils/MenuFilter0449.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFilter0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.action'));
  // TODO: t('toko.header.note') belum ada terjemahan untuk mitra
  lines.push(t('toko.detail.subtitle'));
  lines.push(t("toko.banner.cta"));
  return lines;
}

