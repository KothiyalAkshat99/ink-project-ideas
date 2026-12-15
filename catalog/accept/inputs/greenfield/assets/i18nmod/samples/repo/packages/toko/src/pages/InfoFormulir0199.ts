// toko/pages/InfoFormulir0199.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoFormulir0199(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.form.note"));
  lines.push(t('toko.detail.help', { amount: fmtRp(total) }));
  lines.push(t('toko.form.help'));
  lines.push(t("toko.header.note"));
  lines.push(tp('toko.count.stores', items.length));
  lines.push(t("toko.error.cta"));
  lines.push(t('toko.list.title'));
  return lines;
}

