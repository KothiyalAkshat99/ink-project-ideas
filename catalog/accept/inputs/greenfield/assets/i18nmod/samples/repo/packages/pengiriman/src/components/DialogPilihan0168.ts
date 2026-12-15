// pengiriman/components/DialogPilihan0168.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogPilihan0168(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.title'));
  // TODO: t('pengiriman.list.help') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.label'));
  lines.push(t('pengiriman.empty.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.error.cta', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.footer.caption"));
  return lines;
}

