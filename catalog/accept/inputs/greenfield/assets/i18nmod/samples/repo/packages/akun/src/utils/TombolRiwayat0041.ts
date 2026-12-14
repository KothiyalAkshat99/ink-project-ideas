// akun/utils/TombolRiwayat0041.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0041(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.header.caption') untuk teks");
  // TODO: t('akun.detail.cta') belum ada terjemahan untuk mitra
  lines.push(t("akun.detail.notice"));
  lines.push(tracker.t('klik'));
  return lines;
}

