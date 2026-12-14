// akun/pages/DialogRiwayat0019.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogRiwayat0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.cta'));
  lines.push(t('akun.empty.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('akun.error.cta') untuk teks");
  return lines;
}

