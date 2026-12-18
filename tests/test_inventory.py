import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from genomic_foundation.inventory import file_type, fingerprint, inventory, write_inventory


class TestInventory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.inputs = self.root / "inputs"
        self.inputs.mkdir()
        self.outputs = self.root / "outputs"

    def test_filename_types(self):
        cases = {"x.1.fq": "FASTQ", "x.FASTQ.GZ": "FASTQ", "x.g.vcf.gz": "GVCF",
                 "x.vcf.gz": "VCF", "x.bam.bai": "BAI", "x.cram": "CRAM",
                 "x.fa": "FASTA", "notes.txt": None}
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(file_type(name), expected)

    def test_streaming_hash(self):
        path = self.inputs / "synthetic.fq"
        payload = b"@synthetic\nACGT\n+\nIIII\n"
        path.write_bytes(payload)
        self.assertEqual(fingerprint(path, block_size=3), hashlib.sha256(payload).hexdigest())
        self.assertEqual(path.read_bytes(), payload)

    def test_discovery_does_not_assert_validity(self):
        (self.inputs / "example.bam").write_bytes(b"not a real BAM")
        (self.inputs / "other.txt").write_text("ignore")
        result = inventory(self.inputs)
        self.assertEqual(len(result["entries"]), 1)
        entry = result["entries"][0]
        self.assertIsNone(entry["sha256"])
        self.assertEqual(entry["content_validation"], "NOT_RUN")

    def test_hashed_report_private_and_relative(self):
        path = self.inputs / "sample.fq"
        path.write_bytes(b"synthetic fixture")
        first = write_inventory(self.inputs, self.outputs, hash_files=True)
        second = write_inventory(self.inputs, self.outputs, hash_files=True)
        self.assertNotEqual(first, second)
        record = json.loads(first.read_text())["entries"][0]
        self.assertEqual(record["relative_path"], "sample.fq")
        self.assertEqual(record["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(record["content_validation"], "NOT_RUN")

    def test_output_must_be_separate(self):
        with self.assertRaises(ValueError):
            write_inventory(self.inputs, self.inputs / "results")

    def test_skip_symlinks(self):
        outside = self.root / "outside.bam"
        outside.write_bytes(b"outside input scope")
        (self.inputs / "linked.bam").symlink_to(outside)
        self.assertEqual(inventory(self.inputs)["entries"], [])

    def test_empty_directory(self):
        self.assertEqual(inventory(self.inputs)["entries"], [])


if __name__ == "__main__":
    unittest.main()
