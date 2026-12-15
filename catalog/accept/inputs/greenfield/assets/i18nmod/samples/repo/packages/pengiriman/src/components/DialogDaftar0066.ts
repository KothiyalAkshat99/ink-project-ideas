// pengiriman/components/DialogDaftar0066.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDaftar0066(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push("pakai t('pengiriman.error.note') untuk teks");
  lines.push(t('pengiriman.dialog.hint', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.error.cta') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.list.cta'));
  lines.push(t('pengiriman.header.help'));
  return lines;
}

