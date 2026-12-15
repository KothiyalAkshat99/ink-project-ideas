// toko/pages/KartuStatus0412.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuStatus0412(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  // TODO: t('toko.footer.notice') belum ada terjemahan untuk mitra
  // TODO: t('toko.banner.cta') belum ada terjemahan untuk mitra
  lines.push("pakai t('toko.footer.help') untuk teks");
  lines.push("pakai t('toko.list.caption') untuk teks");
  lines.push("pakai t('toko.banner.label') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

