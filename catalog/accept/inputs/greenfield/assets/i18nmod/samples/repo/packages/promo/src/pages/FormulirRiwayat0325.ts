// promo/pages/FormulirRiwayat0325.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRiwayat0325(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.summary.help') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.note'));
  lines.push(t('promo.list.notice'));
  // TODO: t('promo.error.label') belum ada terjemahan untuk mitra
  lines.push(t("promo.header.caption"));
  lines.push(t("promo.form.cta"));
  lines.push(t("promo.detail.action", { amount: fmtRp(total) }));
  return lines;
}

