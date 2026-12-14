// pengiriman/components/TabelKesalahan0363.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKesalahan0363(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.error.notice", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.list.help", { amount: fmtRp(total) }));
  lines.push(t("pengiriman.header.title"));
  // TODO: t('pengiriman.error.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

