// pengiriman/pages/KesalahanBanner0226.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0226(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.dialog.action"));
  lines.push(t("pengiriman.detail.hint", { amount: fmtRp(total) }));
  // TODO: t('pengiriman.footer.hint') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.form.notice', { amount: fmtRp(total) }));
  return lines;
}

