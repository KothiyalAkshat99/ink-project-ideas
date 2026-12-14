// pengiriman/pages/RingkasanBantuan0199.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBantuan0199(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.cta', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.footer.title"));
  lines.push(t("pengiriman.empty.subtitle"));
  lines.push(t("pengiriman.detail.label", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.label'));
  return lines;
}

