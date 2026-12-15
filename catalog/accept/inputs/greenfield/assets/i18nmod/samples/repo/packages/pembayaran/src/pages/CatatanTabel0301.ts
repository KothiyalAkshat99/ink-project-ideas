// pembayaran/pages/CatatanTabel0301.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanTabel0301(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.help'));
  lines.push(t("pembayaran.list.label"));
  lines.push(t('pembayaran.form.action'));
  lines.push("pakai t('pembayaran.footer.notice') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

