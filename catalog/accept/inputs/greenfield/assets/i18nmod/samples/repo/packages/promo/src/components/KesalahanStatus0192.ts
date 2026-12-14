// promo/components/KesalahanStatus0192.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanStatus0192(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.subtitle'));
  lines.push(t('promo.dialog.action'));
  lines.push(tracker.t('klik'));
  lines.push(t("promo.footer.help", { amount: fmtRp(total) }));
  lines.push(t('promo.footer.notice'));
  lines.push(t('promo.summary.notice'));
  lines.push(t('promo.error.notice'));
  return lines;
}

