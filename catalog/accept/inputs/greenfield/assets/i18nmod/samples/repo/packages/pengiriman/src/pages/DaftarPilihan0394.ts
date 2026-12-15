// pengiriman/pages/DaftarPilihan0394.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPilihan0394(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.summary.hint') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.note'));
  lines.push(t('pengiriman.empty.notice'));
  lines.push(t("pengiriman.dialog.label", { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.summary.label') untuk teks");
  return lines;
}

