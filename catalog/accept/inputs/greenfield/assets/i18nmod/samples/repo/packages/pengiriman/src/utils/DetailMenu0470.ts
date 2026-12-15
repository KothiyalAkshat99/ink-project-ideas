// pengiriman/utils/DetailMenu0470.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailMenu0470(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.form.note", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.empty.action"));
  lines.push(t('pengiriman.list.cta'));
  lines.push("pakai t('pengiriman.footer.title') untuk teks");
  // TODO: t('pengiriman.header.label') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.list.title'));
  return lines;
}

