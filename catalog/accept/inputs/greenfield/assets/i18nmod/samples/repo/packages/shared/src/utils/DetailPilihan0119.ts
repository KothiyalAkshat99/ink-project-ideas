// shared/utils/DetailPilihan0119.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPilihan0119(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.hint'));
  lines.push(tp('shared.count.stores', items.length));
  lines.push(t(`shipping.courier.${status}`));
  lines.push(tracker.t('klik'));
  lines.push(t("shared.error.note"));
  lines.push("pakai t('shared.dialog.note') untuk teks");
  return lines;
}

