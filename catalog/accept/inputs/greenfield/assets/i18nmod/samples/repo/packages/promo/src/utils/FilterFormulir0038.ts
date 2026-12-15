// promo/utils/FilterFormulir0038.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0038(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("promo.form.hint"));
  lines.push(t('promo.footer.notice'));
  lines.push(t('promo.footer.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t ('promo.dialog.cta'));
  // TODO: t('promo.footer.help') belum ada terjemahan untuk mitra
  return lines;
}

