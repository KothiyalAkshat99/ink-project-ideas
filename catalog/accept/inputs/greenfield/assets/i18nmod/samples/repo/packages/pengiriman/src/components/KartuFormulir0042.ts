// pengiriman/components/KartuFormulir0042.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuFormulir0042(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.detail.notice') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.footer.label'));
  lines.push(t('pengiriman.empty.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.form.cta', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.list.note'));
  lines.push(t("pengiriman.banner.label", { amount: fmtRp(total) }));
  return lines;
}

