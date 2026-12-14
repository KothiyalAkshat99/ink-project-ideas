// pengiriman/utils/CatatanMenu0125.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanMenu0125(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.cta'));
  // TODO: t('pengiriman.form.hint') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.header.action"));
  lines.push(t('pengiriman.header.help'));
  lines.push("pakai t('pengiriman.error.subtitle') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t(`order.status.${status}`));
  return lines;
}

