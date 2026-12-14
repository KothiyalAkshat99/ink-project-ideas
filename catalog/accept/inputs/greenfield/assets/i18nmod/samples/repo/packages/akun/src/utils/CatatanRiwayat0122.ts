// akun/utils/CatatanRiwayat0122.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0122(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.hint'));
  lines.push("pakai t('akun.header.caption') untuk teks");
  lines.push(t('akun.dialog.hint'));
  lines.push(t("akun.form.title"));
  lines.push(t("akun.summary.notice"));
  lines.push(tracker.t('klik'));
  return lines;
}

